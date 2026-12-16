"""Report formats generated from exactly the same evaluation results."""

from collections import Counter
from dataclasses import asdict, dataclass
from html import escape
import json
from pathlib import Path
from xml.etree import ElementTree


REPORT_SCHEMA = 'agent-lab-regression-report-v1'
STATUS = {'pass': '通过', 'fail': '失败', 'blocked': '证据不足'}
LABELS = {
    'regression': '由通过转为失败', 'lost_evidence': '原有证据不可用',
    'improvement': '由失败转为通过', 'new_evidence': '补齐证据并通过',
    'observed_failure': '新证据显示失败', 'evidence_unavailable': '失败结果暂不可复核',
}
METHOD = ('结果仅对应这份验收计划与保存的运行记录。不同证据类别或无法读取的运行分别查看，'
          '课程评分与平台内验收仍由原流程完成。')


@dataclass(frozen=True)
class Change:
    check: str
    before: str
    after: str
    kind: str


@dataclass(frozen=True)
class Comparison:
    candidate: str
    comparable: bool
    reason: str
    changes: tuple[Change, ...]


TRANSITIONS = {
    ('pass', 'fail'): 'regression',
    ('pass', 'blocked'): 'lost_evidence',
    ('fail', 'pass'): 'improvement',
    ('blocked', 'pass'): 'new_evidence',
    ('blocked', 'fail'): 'observed_failure',
    ('fail', 'blocked'): 'evidence_unavailable',
}


def compare_runs(baseline, candidate):
    if baseline.error or candidate.error:
        return Comparison(candidate.name, False, 'At least one snapshot could not be read', ())
    if baseline.exclusion or candidate.exclusion:
        return Comparison(candidate.name, False, 'Plan excludes at least one evidence class', ())
    if baseline.evidence != candidate.evidence:
        return Comparison(candidate.name, False, 'Evidence classes differ', ())
    changes = []
    for old, new in zip(baseline.checks, candidate.checks, strict=True):
        if old.id != new.id:
            raise ValueError('Comparisons require identical ordered check IDs')
        if old.status != new.status:
            changes.append(Change(new.id, old.status, new.status, TRANSITIONS[old.status, new.status]))
    return Comparison(candidate.name, True, 'Same plan and evidence class', tuple(changes))


def tally(run):
    counts = Counter(check.status for check in run.checks)
    return {status: counts[status] for status in STATUS}


def machine_report(plan, runs, baseline, comparisons):
    rows = []
    for run in runs:
        record = asdict(run)
        record['counts'] = tally(run)
        rows.append(record)
    return {
        'schema': REPORT_SCHEMA, 'plan': {'name': plan.name, 'sha256': plan.sha256},
        'baseline': baseline, 'method': METHOD, 'runs': rows,
        'comparisons': [asdict(comparison) for comparison in comparisons],
    }


def printable(value):
    return ''.join(char if char.isprintable() else ' ' for char in str(value))


def markdown(value):
    # Links, pipes and markup in titles or local filenames remain visible as text.
    return ''.join('\\' + char if char in r'\`*_{}[]()#+-.!<>|&:' else char
                   for char in printable(value))


def report_row(values):
    return '| ' + ' | '.join(markdown(value) for value in values) + ' |'


def output_baselines(baseline, comparisons):
    if baseline is None:
        return []
    lines = ['## 基线对比', '', f'参考运行 **{markdown(baseline)}**。', '']
    for comparison in comparisons:
        lines.extend([f'### {markdown(comparison.candidate)}', ''])
        if not comparison.comparable:
            lines.extend([markdown(comparison.reason), ''])
        elif not comparison.changes:
            lines.extend(['检查状态无变化。', ''])
        else:
            lines.extend([report_row(('检查', '基线', '本次', '变化')), '| --- | --- | --- | --- |'])
            lines.extend(report_row((change.check, STATUS[change.before], STATUS[change.after], LABELS[change.kind]))
                         for change in comparison.changes)
            lines.append('')
    return lines


def markdown_report(plan, runs, baseline, comparisons):
    lines = [f'# {markdown(plan.name)}', '', METHOD, '', f'计划 SHA-256 `{plan.sha256}`。', '',
             '## 运行汇总', '', report_row(('运行', '证据类别', '通过', '失败', '证据不足')),
             '| --- | --- | ---: | ---: | ---: |']
    for run in runs:
        lines.append(report_row((run.name, run.evidence or '无法读取', *tally(run).values())))
    lines.append('')
    lines.extend(output_baselines(baseline, comparisons))
    for run in runs:
        lines.extend([f'## {markdown(run.name)}', '', f'来源 **{markdown(run.source)}**。', ''])
        if run.summary_sha256:
            lines.extend([f'摘要 SHA-256 `{run.summary_sha256}`。', ''])
        if run.error:
            lines.extend([markdown(run.error), ''])
        lines.extend([report_row(('检查', '结果', '依据', '任务', '文件')),
                      '| --- | --- | --- | --- | --- |'])
        for check in run.checks:
            lines.append(report_row((check.label, STATUS[check.status], check.detail, check.task or '', check.path or '')))
        lines.append('')
    return '\n'.join(lines)


def xml_text(value):
    return printable(value)


def junit_report(plan, runs):
    root = ElementTree.Element('testsuites', name=xml_text(plan.name))
    total = Counter()
    for run in runs:
        counts = tally(run)
        total.update(counts)
        suite = ElementTree.SubElement(root, 'testsuite', name=run.name, tests=str(len(run.checks)),
                                       failures=str(counts['fail']), skipped=str(counts['blocked']), errors='0')
        properties = ElementTree.SubElement(suite, 'properties')
        for key, value in {
            'plan_sha256': plan.sha256, 'evidence_class': run.evidence or 'unavailable',
            'summary_sha256': run.summary_sha256 or '', 'source': run.source,
        }.items():
            ElementTree.SubElement(properties, 'property', name=key, value=xml_text(value))
        if run.error:
            ElementTree.SubElement(suite, 'system-err').text = xml_text(run.error)
        for check in run.checks:
            case = ElementTree.SubElement(suite, 'testcase', name=check.id, classname=run.name + '.' + check.kind)
            if check.status != 'pass':
                tag = 'failure' if check.status == 'fail' else 'skipped'
                ElementTree.SubElement(case, tag, message=xml_text(check.detail)).text = xml_text(check.detail)
    root.attrib.update(tests=str(sum(total.values())), failures=str(total['fail']),
                       skipped=str(total['blocked']), errors='0')
    ElementTree.indent(root)
    return ElementTree.tostring(root, encoding='unicode', xml_declaration=True) + '\n'


def html_text(value):
    return escape(printable(value))


def html_checks(run):
    rows = []
    for check in run.checks:
        rows.append(
            f'<tr><th scope="row">{html_text(check.label)}</th>'
            f'<td><span class="badge {check.status}">{STATUS[check.status]}</span></td>'
            f'<td>{html_text(check.detail)}</td><td>{html_text(check.path or "")}</td></tr>'
        )
    return (
        f'<details{" open" if any(check.status != "pass" for check in run.checks) else ""}>'
        f'<summary>{html_text(run.name)}</summary><p>{html_text(run.source)}</p>'
        + (f'<p class="fail-note">{html_text(run.error)}</p>' if run.error else '')
        + '<div class="table-scroll"><table><thead><tr><th>检查</th><th>结果</th><th>依据</th><th>文件</th>'
        '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div></details>'
    )


def html_comparisons(baseline, comparisons):
    if baseline is None:
        return ''
    sections = []
    for comparison in comparisons:
        heading = f'<h3>{html_text(comparison.candidate)}</h3>'
        if not comparison.comparable:
            body = '<p>' + html_text(comparison.reason) + '</p>'
        elif not comparison.changes:
            body = '<p>检查状态无变化。</p>'
        else:
            body = '<ul>' + ''.join(
                f'<li><code>{html_text(change.check)}</code> {LABELS[change.kind]}</li>'
                for change in comparison.changes
            ) + '</ul>'
        sections.append(heading + body)
    return '<section><h2>基线对比</h2><p>参考运行 ' + html_text(baseline) + '</p>' + ''.join(sections) + '</section>'


def html_overview(runs):
    cards = []
    for run in runs:
        metrics = ''.join(
            f'<div><dt>{STATUS[status]}</dt><dd>{count}</dd></div>' for status, count in tally(run).items()
        )
        cards.append(
            f'<article><h3>{html_text(run.name)}</h3><p>{html_text(run.evidence or "无法读取")}</p>'
            f'<dl>{metrics}</dl></article>'
        )
    return '<section><h2>运行汇总</h2><div class="cards">' + ''.join(cards) + '</div></section>'


def html_report(plan, runs, baseline, comparisons):
    template = Path(__file__).with_name('report.html').read_text(encoding='utf-8')
    sections = html_overview(runs) + html_comparisons(baseline, comparisons)
    sections += '<section><h2>检查明细</h2>' + ''.join(html_checks(run) for run in runs) + '</section>'
    # Split on template placeholders only. Embedded task text cannot become a placeholder.
    top, body = template.split('%%BODY%%', 1)
    top = top.replace('%%METHOD%%', METHOD).replace('%%TITLE%%', html_text(plan.name))
    return top + sections + body


def reports(plan, runs, baseline, comparisons):
    return {
        'report.json': json.dumps(machine_report(plan, runs, baseline, comparisons),
                                  ensure_ascii=True, indent=2, allow_nan=False) + '\n',
        'report.md': markdown_report(plan, runs, baseline, comparisons),
        'report.html': html_report(plan, runs, baseline, comparisons),
        'junit.xml': junit_report(plan, runs),
    }
