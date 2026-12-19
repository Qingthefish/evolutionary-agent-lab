'use strict';

const byId = id => document.getElementById(id);
const data = JSON.parse(byId('timeline-data').textContent);
const PAGE_SIZE = 35;
const categories = new Map([
  ['task', '任务'], ['human', '人工交互'], ['tool', '工具'],
  ['artifact', '文件与交接'], ['model', '模型记录'], ['other', '其他']
]);
const taskById = new Map(data.tasks.map(task => [task.id, task]));
const eventBySequence = new Map(data.events.map(event => [event.sequence, event]));
const children = new Map();
for (const task of data.tasks) {
  if (task.parent === null) continue;
  if (!children.has(task.parent)) children.set(task.parent, []);
  children.get(task.parent).push(task.id);
}
const state = { page: 0, selected: null, matches: [], buttons: new Map() };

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

function dateLabel(unixSeconds) {
  return new Date(unixSeconds * 1000).toISOString().replace('T', ' ').replace('Z', ' UTC');
}

function descriptionList(rows) {
  const list = element('dl');
  for (const [label, value] of rows) list.append(element('dt', label), element('dd', value));
  return list;
}

function describeCoverage() {
  const report = data.coverage;
  const metrics = [
    ['任务', data.tasks.length], ['事件', data.events.length], ['待人工处理', report.pending_boundaries],
    ['执行结果未知', report.uncertain_boundaries]
  ];
  byId('source').textContent = [data.source, data.evidence, dateLabel(data.snapshot)].join(' · ');
  byId('metrics').replaceChildren(...metrics.map(([label, value]) => {
    const card = element('article', undefined, 'metric');
    card.append(element('strong', value), element('span', label));
    return card;
  }));
  const notes = ['按导出事件的原始序号排序。'];
  if (report.unseen_sequence_numbers) {
    notes.push('已见序号之间有 ' + report.unseen_sequence_numbers + ' 个序号未出现在本次导出。');
  }
  if (report.clock_reversals) notes.push('共有 ' + report.clock_reversals + ' 处相邻事件的时间戳逆序。');
  if (report.nonterminal_tasks) notes.push(report.nonterminal_tasks + ' 项任务在导出时尚未结束。');
  if (report.not_posted.length) notes.push('未提交 ' + report.not_posted.join('、') + '。');
  byId('coverage').textContent = notes.join('');
  for (const [name, hash] of Object.entries(data.input_sha256)) {
    byId('fingerprints').append(element('dt', name), element('dd', hash));
  }
}

function taskScope(id, includeChildren) {
  if (!id) return null;
  const found = new Set([id]);
  if (includeChildren) {
    const stack = [id];
    while (stack.length) {
      const parent = stack.pop();
      for (const child of children.get(parent) ?? []) {
        found.add(child);
        stack.push(child);
      }
    }
  }
  return found;
}

const searchable = new Map(data.events.map(event => {
  const task = taskById.get(event.task);
  const text = [event.sequence, event.kind, event.actor, task.title, task.id, task.assignee,
    event.snapshot_status, ...Object.values(event.details)].join(' ').toLocaleLowerCase();
  return [event.sequence, text];
}));

function applyFilters() {
  const scope = taskScope(byId('task').value, byId('descendants').checked);
  const category = byId('category').value;
  const words = byId('search').value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  state.matches = data.events.filter(event => (
    (!scope || scope.has(event.task)) && (!category || event.category === category) &&
    words.every(word => searchable.get(event.sequence).includes(word))
  ));
  state.page = 0;
  showPage();
}

function select(sequence) {
  state.selected = sequence;
  for (const [number, button] of state.buttons) {
    button.setAttribute('aria-pressed', String(number === sequence));
  }
  showEvent(eventBySequence.get(sequence));
}

function jumpToEvent(value) {
  const sequence = /^[1-9][0-9]{0,15}$/.test(value) ? Number(value) : NaN;
  const status = byId('event-jump-status');
  if (!Number.isSafeInteger(sequence) || !eventBySequence.has(sequence)) {
    status.textContent = '本次导出没有这个原始事件序号。';
    return;
  }
  let position = state.matches.findIndex(event => event.sequence === sequence);
  if (position === -1) {
    for (const id of ['search', 'category', 'task']) byId(id).value = '';
    state.matches = data.events;
    position = data.events.findIndex(event => event.sequence === sequence);
    status.textContent = '已清除过滤条件并定位到 #' + sequence + '。';
  } else {
    status.textContent = '已定位到 #' + sequence + '。';
  }
  state.selected = sequence;
  state.page = Math.floor(position / PAGE_SIZE);
  showPage();
  byId('event-number').value = String(sequence);
  state.buttons.get(sequence).focus();
}

function openEventLink() {
  const match = /^#event-(.+)$/.exec(window.location.hash);
  if (match) jumpToEvent(match[1]);
}

function showPage() {
  const start = state.page * PAGE_SIZE;
  const rows = state.matches.slice(start, start + PAGE_SIZE);
  const pages = Math.max(1, Math.ceil(state.matches.length / PAGE_SIZE));
  byId('count').textContent = state.matches.length + ' 条事件';
  byId('page').textContent = '第 ' + (state.page + 1) + ' / ' + pages + ' 页';
  byId('previous').disabled = state.page === 0;
  byId('next').disabled = state.page + 1 >= pages;
  state.buttons = new Map();
  const fragment = document.createDocumentFragment();
  for (const event of rows) {
    const node = element('li');
    const button = element('button');
    button.type = 'button';
    const content = element('span');
    const task = taskById.get(event.task);
    content.append(element('b', event.kind), element('span',
      [categories.get(event.category), event.actor, task.title].join(' · '), 'muted'));
    button.append(element('span', '#' + event.sequence, 'sequence'), content);
    button.addEventListener('click', () => select(event.sequence));
    state.buttons.set(event.sequence, button);
    node.append(button);
    fragment.append(node);
  }
  byId('events').replaceChildren(fragment);
  select(state.buttons.has(state.selected) ? state.selected : rows[0]?.sequence ?? null);
}

function taskDetails(task) {
  const rows = [['任务', task.title], ['任务 ID', task.id], ['负责人', task.assignee],
    ['导出时任务状态', task.state], ['创建', dateLabel(task.created)],
    ['结束', task.ended === null ? '无结束记录' : dateLabel(task.ended)]];
  if (task.parent !== null) rows.splice(2, 0, ['上级任务', taskById.get(task.parent).title]);
  return descriptionList(rows);
}

function runnerDetails(runner) {
  const wrapper = element('div');
  wrapper.append(element('h3', '该任务的模型记录'));
  if (runner === null) {
    wrapper.append(element('p', '没有模型运行记录。', 'muted'));
    return wrapper;
  }
  wrapper.append(descriptionList([
    ['导出时运行状态', runner.status], ['已记录的尝试数', runner.attempts],
    ['已报告 token', runner.known_tokens], ['用量未知的轮次', runner.turns_without_usage]
  ]));
  if (runner.turns.length) {
    const fold = element('details');
    const list = element('ul', undefined, 'compact');
    for (const turn of runner.turns) {
      const duration = turn.ended === null ? '未结束' :
        (turn.ended < turn.started ? '时间记录逆序' : (turn.ended - turn.started).toFixed(2) + ' 秒');
      const label = [turn.number, turn.status, duration,
        turn.tokens === null ? '用量未知' : turn.tokens + ' token'];
      list.append(element('li', label.join(' · ')));
    }
    fold.append(element('summary', '模型轮次'), list);
    wrapper.append(fold);
  }
  return wrapper;
}

function showEvent(event) {
  const detail = byId('detail');
  const heading = element('h2', '事件详情');
  heading.id = 'detail-title';
  detail.replaceChildren(heading);
  if (!event) {
    detail.append(element('p', '没有符合当前条件的事件。', 'muted'));
    return;
  }
  const rows = [['序号', '#' + event.sequence], ['时间', dateLabel(event.timestamp)],
    ['类型', categories.get(event.category)], ['操作者', event.actor]];
  if (event.snapshot_status) rows.push(['关联回执在导出时的状态', event.snapshot_status]);
  const link = element('a', '此事件的定位链接');
  link.href = '#event-' + event.sequence;
  detail.append(element('p', event.kind), descriptionList(rows), link);
  if (Object.keys(event.details).length) {
    detail.append(element('h3', '事件字段'), descriptionList(Object.entries(event.details)));
  }
  const task = taskById.get(event.task);
  detail.append(element('h3', '关联任务'), taskDetails(task), runnerDetails(task.runner));
}

describeCoverage();
byId('category').append(option('', '全部'), ...Array.from(categories, ([value, label]) =>
  option(value, label + '（' + (data.category_counts[value] ?? 0) + '）')));
byId('task').append(option('', '全部任务'));
for (const task of data.tasks) {
  byId('task').append(option(task.id, task.title + ' · ' + task.assignee + ' · ' + task.id.slice(0, 8)));
}
byId('search').addEventListener('input', applyFilters);
for (const id of ['category', 'task', 'descendants']) byId(id).addEventListener('change', applyFilters);
byId('previous').addEventListener('click', () => { state.page -= 1; showPage(); });
byId('next').addEventListener('click', () => { state.page += 1; showPage(); });
byId('event-jump').addEventListener('submit', event => {
  event.preventDefault();
  jumpToEvent(byId('event-number').value.trim());
});
window.addEventListener('hashchange', openEventLink);
applyFilters();
openEventLink();
