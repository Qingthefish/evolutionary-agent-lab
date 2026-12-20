"""Find visually equivalent names and filesystem portability hazards."""

import unicodedata
from collections import defaultdict
from pathlib import PurePosixPath
from ..cli import analyze


def inspect(source):
    groups = defaultdict(list)
    unsafe = []
    for key, entry in source.source_files.items():
        name = PurePosixPath(entry['name']).name
        normal = unicodedata.normalize('NFC', name).casefold()
        groups[normal].append((key, name))
        if name.endswith((' ', '.')) or any(char in '<>:"|?*' for char in name):
            unsafe.append({'document': key, 'name': name})
    collisions = [{'files': files} for files in groups.values()
                  if len({name for _, name in files}) > 1]
    return {'portable_name_aliases': collisions, 'nonportable_names': unsafe}


if __name__ == '__main__':
    analyze(inspect, __doc__)
