"""Generate a Markdown handoff sheet containing intake metadata."""

import string


def safe_text(value):
    display = ''.join(char if char.isprintable() else ' ' for char in str(value))
    return ''.join('\\' + char if char in string.punctuation else char for char in display)


def row(values):
    return '| ' + ' | '.join(map(safe_text, values)) + ' |'


def render(data):
    output = ['# Task intake inspection', '', f'Format **{safe_text(data["format"])}**.',
              f'Canonical content SHA-256 `{data["canonical_content_sha256"]}`.', '',
              '## Documents', '', row(('Document', 'Kind', 'Bytes', 'SHA-256')),
              '| --- | --- | ---: | --- |']
    for record in data['documents']:
        output.append(row((record['name'], record['kind'], record['bytes'], record['sha256'])))
    output.extend(['', '## Groups', '', row(('Group', 'Roles', 'Tasks')), '| --- | ---: | ---: |'])
    for group, counts in data['groups'].items():
        output.append(row((group, counts['roles'], counts['tasks'])))
    if data['findings']:
        output += ['', '## Packaging review', '', row(('Finding', 'Document', 'Count')),
                   '| --- | --- | ---: |']
        for finding in data['findings']:
            output.append(row((finding['code'], finding['document'], finding['count'])))
    output += ['', 'Review findings are packaging observations. They do not grade task answers.', '']
    return '\n'.join(output)
