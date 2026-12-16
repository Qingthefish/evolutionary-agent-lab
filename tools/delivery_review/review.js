'use strict';

const byId = id => document.getElementById(id);
const data = JSON.parse(byId('review-data').textContent);
const review = new Map();
const taskLabels = new Map(Object.entries({
  succeeded: '成功', failed: '失败', running: '运行中', pending: '待处理',
  cancelled: '已取消', waiting_input: '等待人工', waiting_approval: '等待审批'
}));
const fileLabels = new Map(Object.entries({
  checked: '校验通过', unverified: '待校验', missing: 'ZIP 中缺失', mismatch: '内容校验失败',
  deleted: '记录为已删除', omitted: '导出时省略', unexpected: '意外包含'
}));
const problemStates = new Set(['missing', 'mismatch', 'unexpected']);
let active = 'current';
let selected = null;
let taskButtons = new Map();

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function option(value, label) {
  const node = element('option', label);
  node.value = value;
  return node;
}

function taskState(state) {
  return state === null ? '无记录' : taskLabels.get(state) ?? state;
}

function timestamp(value) {
  const time = new Date(value * 1000);
  return Number.isNaN(time.getTime()) ? value + ' Unix 秒' : time.toLocaleString('zh-CN');
}

function groupByTask(items) {
  const groups = new Map();
  for (const item of items) {
    if (!groups.has(item.task)) groups.set(item.task, []);
    groups.get(item.task).push(item);
  }
  return groups;
}

const snapshots = new Map();
for (const key of ['current', 'previous']) {
  const record = data[key];
  if (!record) continue;
  const roots = [];
  const children = new Map();
  for (const task of Object.values(record.tasks)) {
    if (task.parent === null) {
      roots.push(task);
    } else {
      if (!children.has(task.parent)) children.set(task.parent, []);
      children.get(task.parent).push(task);
    }
  }
  const ordered = [];
  const stack = roots.slice().reverse();
  while (stack.length) {
    const task = stack.pop();
    ordered.push(task);
    const direct = children.get(task.id) ?? [];
    for (let index = direct.length - 1; index >= 0; index -= 1) stack.push(direct[index]);
  }
  snapshots.set(key, {
    record, ordered, files: groupByTask(Object.values(record.files)),
    pending: groupByTask(record.pending), uncertain: groupByTask(record.uncertain)
  });
  review.set(key, new Map());
}

function renderSnapshot() {
  const { record, ordered } = snapshots.get(active);
  const files = Object.values(record.files);
  byId('source').textContent = record.name + ' · ' + timestamp(record.snapshot);
  byId('mode').textContent = record.evidence + (record.mode === 'archive'
    ? ' · 已读取 ZIP 并校验其中可用的产物' : ' · 仅提供摘要，文件字节待校验');
  const metrics = [
    ['主任务成功／应有', record.counts.roots.succeeded + ' / ' + record.counts.roots.expected],
    ['子任务成功／应有', record.counts.subtasks.succeeded + ' / ' + record.counts.subtasks.expected],
    ['待处理／执行结果未知', record.pending.length + ' / ' + record.uncertain.length],
    ['通过校验／已复制', files.filter(file => file.state === 'checked').length + ' / ' +
      files.filter(file => file.exported).length]
  ];
  byId('overview').replaceChildren(...metrics.map(([title, value]) => {
    const block = element('div', undefined, 'metric');
    block.append(element('strong', value), element('span', title, 'muted'));
    return block;
  }));
  const warnings = files.filter(file => problemStates.has(file.state))
    .map(file => ({ task: file.task, text: file.path + ' · ' + fileLabels.get(file.state) }));
  for (const path of record.stray) warnings.push({ text: path + ' · 摘要无对应记录' });
  byId('warnings').hidden = warnings.length === 0;
  const rows = document.createDocumentFragment();
  for (const warning of warnings) {
    const text = warning.task ? warning.text + ' · ' + warning.task : warning.text;
    rows.append(element('li', text));
  }
  byId('warning-list').replaceChildren(rows);

  byId('not-posted').hidden = record.not_posted.length === 0;
  byId('not-posted').textContent = '未提交任务（计入主任务分母） ' + record.not_posted.join('、');
  const status = byId('status');
  const oldStatus = status.value;
  const states = [...new Set(ordered.map(task => task.state))].sort();
  status.replaceChildren(option('', '全部'), ...states.map(state => option(state, taskState(state))));
  if (states.includes(oldStatus)) status.value = oldStatus;
  renderList();
}

function selectTask(id) {
  selected = id;
  for (const [taskId, button] of taskButtons) button.setAttribute('aria-pressed', String(taskId === id));
  renderDetail();
}

function renderList() {
  const query = byId('search').value.trim().toLocaleLowerCase();
  const status = byId('status').value;
  const tasks = snapshots.get(active).ordered.filter(task => (
    (!status || task.state === status) &&
    (!query || [task.title, task.assignee, task.id].some(value => value.toLocaleLowerCase().includes(query)))
  ));
  byId('match-count').textContent = tasks.length + ' 项任务';
  if (!tasks.some(task => task.id === selected)) selected = tasks[0]?.id ?? null;
  taskButtons = new Map();
  const rows = document.createDocumentFragment();
  for (const task of tasks) {
    const row = element('li', undefined, task.parent === null ? '' : 'child');
    const button = element('button', undefined, 'task-button');
    button.type = 'button';
    button.append(element('strong', task.title), element('span', task.assignee + ' · ' + taskState(task.state), 'muted'));
    button.addEventListener('click', () => selectTask(task.id));
    taskButtons.set(task.id, button);
    row.append(button);
    rows.append(row);
  }
  byId('task-list').replaceChildren(rows);
  selectTask(selected);
}

function artifactTable(files) {
  const table = element('table', undefined, 'file-table');
  const header = table.createTHead().insertRow();
  for (const label of ['路径', '核验状态']) {
    const cell = element('th', label);
    cell.scope = 'col';
    header.append(cell);
  }
  const body = table.createTBody();
  for (const file of files) {
    const row = body.insertRow();
    const path = row.insertCell();
    path.textContent = file.path;
    const state = row.insertCell();
    state.append(element('span', fileLabels.get(file.state),
      problemStates.has(file.state) ? 'badge alert' : 'badge'));
    if (file.reason) state.append(element('span', file.reason, 'muted file-info'));
    if (file.sha256) state.append(element('code', file.size + ' B · ' + file.sha256, 'file-info'));
  }
  return table;
}

function reviewControls(id) {
  const marks = review.get(active);
  if (!marks.has(id)) marks.set(id, { done: false, note: '' });
  const mark = marks.get(id);
  const panel = element('div', undefined, 'review-controls');
  const label = element('label');
  const checkbox = element('input');
  checkbox.type = 'checkbox';
  checkbox.checked = mark.done;
  checkbox.addEventListener('change', () => { mark.done = checkbox.checked; });
  label.append(checkbox, ' 已人工复核');
  const noteLabel = element('label', '复核备注', 'note-label');
  const note = element('textarea');
  note.value = mark.note;
  note.addEventListener('input', () => { mark.note = note.value; });
  noteLabel.append(note);
  panel.append(label, noteLabel);
  return panel;
}

function renderDetail() {
  const detail = byId('detail');
  if (selected === null) {
    detail.replaceChildren(element('p', '没有符合条件的任务。', 'muted'));
    return;
  }
  const { record, files, pending, uncertain } = snapshots.get(active);
  const task = record.tasks[selected];
  const waits = pending.get(task.id) ?? [];
  const unknown = uncertain.get(task.id) ?? [];
  const artifacts = files.get(task.id) ?? [];
  const perTask = element('div', undefined, 'task-meta muted');
  perTask.append(element('p', task.assignee + ' · ' + task.id));
  if (task.parent !== null) perTask.append(element('p', '上级任务 ' + record.tasks[task.parent].title));
  const elapsed = task.duration_kind === 'final' ? '最终用时 ' : '截至导出时已用 ';
  const formatSeconds = new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 2 });
  perTask.append(element('p', elapsed + formatSeconds.format(task.elapsed) +
    ' 秒 · 人工等待 ' + formatSeconds.format(task.human_wait) + ' 秒'));
  detail.replaceChildren(element('h2', task.title), perTask, element('span', taskState(task.state), 'badge'));
  if (waits.length || unknown.length) {
    const entries = element('ul', undefined, 'boundary-list');
    for (const [name, items] of [['待处理', waits], ['执行结果未知', unknown]]) {
      for (const item of items) {
        entries.append(element('li', [name, item.kind, item.status, item.responder].filter(Boolean).join(' · ')));
      }
    }
    detail.append(element('h3', '人工处理与执行记录'), entries);
  }
  detail.append(element('h3', '文件产物'), artifacts.length
    ? artifactTable(artifacts) : element('p', '这个任务没有文件记录。', 'muted'));
  detail.append(reviewControls(task.id));
}

function fileState(file) {
  if (file === null) return '无记录';
  const label = fileLabels.get(file.state);
  return file.sha256 ? label + ' · ' + file.size + ' B · ' + file.sha256 : label;
}

function renderComparison() {
  const diff = data.comparison;
  if (!diff) return;
  byId('comparison').hidden = false;
  byId('comparison-hint').textContent = diff.shared
    ? '按任务 ID 对齐，共 ' + diff.shared + ' 项任务出现在两次导出中。'
    : '没有相同的任务 ID。请切换顶部快照分别查看。';
  if (!diff.shared) return;
  const body = byId('comparison-body');
  for (const [label, rows] of [
    ['任务状态变化', diff.tasks.map(task => task.title + ' · ' + task.task + ' — ' +
      taskState(task.before) + ' → ' + taskState(task.after))],
    ['文件记录与校验变化', diff.files.map(file => file.path + ' · ' + file.task + ' — ' +
      fileState(file.before) + ' → ' + fileState(file.after))]
  ]) {
    const section = element('details');
    const list = element('ul');
    for (const row of rows) list.append(element('li', row));
    section.open = rows.length > 0;
    section.append(element('summary', label + '（' + rows.length + '）'),
      rows.length ? list : element('p', '没有变化。', 'muted'));
    body.append(section);
  }
}

function markdown(value) {
  return value.replace(/[\u0000-\u001f\u007f]+/g, ' ').replace(/[\\`*_{}[\]()#+\-.!<>|&:]/g, '\\$&');
}

function downloadReview() {
  const lines = ['# 交付复核清单', ''];
  for (const [key, { record, ordered }] of snapshots) {
    lines.push('## ' + (key === 'current' ? '当前' : '较早') + '快照', '',
      markdown(record.name) + ' · ' + timestamp(record.snapshot), '');
    const marks = review.get(key);
    if (!ordered.length) lines.push('这个快照没有任务记录。');
    for (const task of ordered) {
      const mark = marks.get(task.id);
      lines.push('- [' + (mark?.done ? 'x' : ' ') + '] ' + markdown(task.title) + ' · ' + markdown(task.id));
      if (mark?.note.trim()) lines.push('  - ' + markdown(mark.note.trim()));
    }
    lines.push('');
  }
  const url = URL.createObjectURL(new Blob([lines.join('\n')], { type: 'text/markdown;charset=utf-8' }));
  const link = element('a');
  link.href = url;
  link.download = 'delivery-review-checklist.md';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

byId('snapshot').append(option('current', '当前'));
if (data.previous) {
  byId('snapshot-control').hidden = false;
  byId('snapshot').append(option('previous', '较早'));
}
byId('snapshot').addEventListener('change', event => {
  active = event.target.value;
  renderSnapshot();
});
byId('search').addEventListener('input', renderList);
byId('status').addEventListener('change', renderList);
byId('download').addEventListener('click', downloadReview);
renderSnapshot();
renderComparison();
