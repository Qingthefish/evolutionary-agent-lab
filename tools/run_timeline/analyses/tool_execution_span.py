"""Measure only explicitly paired tool reservation and result events."""

from ..analysis_cli import event_pairs
from ..analysis_cli import run


def analyze(report):
    pairs = event_pairs(report, ('tool_reserved', 'tool_result'), 'call_id')
    out = []
    for (task, call), record in pairs.items():
        begins, ends = record.get('tool_reserved', []), record.get('tool_result', [])
        if len(begins) != 1 or len(ends) != 1:
            continue
        first, last = begins[0], ends[0]
        seconds = last['timestamp'] - first['timestamp']
        out.append({'task': task, 'call': call, 'name': first['details'].get('name'),
                    'started': first['sequence'], 'finished': last['sequence'],
                    'seconds': round(seconds, 3) if last['sequence'] > first['sequence'] and seconds >= 0 else None})
    return {'paired_spans': out}


if __name__ == '__main__':
    run(analyze, __doc__)
