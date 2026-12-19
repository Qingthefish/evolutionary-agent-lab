"""Identify mixed tab-and-space prefixes in task documents."""

import re
from ..cli import analyze


def inspect(source):
    indentation = re.compile(r'^[ \t]+')
    out = []
    for doc in source.documents:
        mixed, tabs = [], []
        for number, line in enumerate(doc.lines, 1):
            start = indentation.match(line)
            if start and '\t' in start[0]:
                tabs.append(number)
                if ' ' in start[0]:
                    mixed.append(number)
        if tabs:
            out.append({'document': doc.key, 'tab_indents': tabs, 'mixed_indents': mixed})
    return {'indentation': out}


if __name__ == '__main__':
    analyze(inspect, __doc__)
