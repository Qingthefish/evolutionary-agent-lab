"""Check whether archive changes left canonical source members byte-identical."""

from ..cli import analyze


def compare(before, after):
    old = {key: row['sha256'] for key,row in before.source_files.items()}
    new = {key: row['sha256'] for key,row in after.source_files.items()}
    return {'same_source_member_bytes': old == new, 'before_archive': before.archive_sha256,
            'after_archive': after.archive_sha256,
            'archive_repacking_candidate': before.archive_sha256 is not None and after.archive_sha256 is not None
            and before.archive_sha256 != after.archive_sha256 and old == new}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
