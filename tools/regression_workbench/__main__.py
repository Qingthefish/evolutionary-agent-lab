"""Run repeatable release checks against local Agent Lab exports."""

import argparse
from pathlib import Path
import sys

from .contract import InputError, identifier
from .engine import evaluate, unavailable_run
from .inspect import main as inspect_main
from .plan import load_plan
from .report import compare_runs, reports, tally
from .snapshot import open_snapshot


MAX_RUNS = 30


def run_spec(raw):
    if '=' not in raw:
        raise argparse.ArgumentTypeError('use LABEL=PATH for a run')
    label, path = raw.split('=', 1)
    try:
        identifier(label, 'run label')
    except InputError as error:
        raise argparse.ArgumentTypeError(str(error)) from error
    if not path:
        raise argparse.ArgumentTypeError('run input path is empty')
    return label, Path(path)


def evaluate_all(plan, specs):
    all_runs = []
    for label, path in specs:
        try:
            with open_snapshot(path) as snapshot:
                all_runs.append(evaluate(label, plan, snapshot))
        except (InputError, OSError) as error:
            # Include the basename for traceability without disclosing workstation paths.
            detail = error.strerror if isinstance(error, OSError) else str(error)
            all_runs.append(unavailable_run(label, path.name, plan, detail))
    return all_runs


def write_reports(output, documents):
    output.mkdir(mode=0o700)
    written = []
    try:
        for name, content in documents.items():
            destination = output / name
            with destination.open('x', encoding='utf-8', newline='\n') as stream:
                written.append(destination)
                stream.write(content)
    except (OSError, UnicodeError):
        for destination in reversed(written):
            destination.unlink(missing_ok=True)
        output.rmdir()
        raise


def exit_status(runs, changes, gating):
    if any(run.error for run in runs):
        return 2
    if gating == 'all' and any(check.status != 'pass' for run in runs for check in run.checks):
        return 1
    if gating == 'regression' and any(
        not comparison.comparable
        or any(change.kind in {'regression', 'lost_evidence'} for change in comparison.changes)
        for comparison in changes
    ):
        return 1
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == 'inspect':
        return inspect_main(argv[1:])
    parser = argparse.ArgumentParser(
        description=__doc__, allow_abbrev=False,
        epilog='Use "inspect PATH" to list the saved selectors, files, and metrics.',
    )
    parser.add_argument('plan', type=Path, help='Regression plan JSON')
    parser.add_argument('--run', action='append', required=True, type=run_spec, help='LABEL=PATH, may be repeated')
    parser.add_argument('--baseline', help='Label of the reference run')
    parser.add_argument('--output', required=True, type=Path, help='New directory for HTML, Markdown, JSON and JUnit')
    parser.add_argument('--gate', default='all', choices=('all', 'regression', 'report-only'))
    args = parser.parse_args(argv)
    names = [label for label, _ in args.run]
    if len(names) != len(set(names)) or len(names) > MAX_RUNS:
        parser.error(f'provide at most {MAX_RUNS} uniquely labeled runs')
    if args.baseline is not None and (args.baseline not in names or len(names) < 2):
        parser.error('--baseline needs a supplied run label and at least one candidate')
    if args.gate == 'regression' and args.baseline is None:
        parser.error('--gate regression requires --baseline')
    if args.output.exists() or args.output.is_symlink():
        parser.error('--output must be a new directory')

    try:
        plan = load_plan(args.plan)
        runs = evaluate_all(plan, args.run)
        changes = []
        if args.baseline is not None:
            baseline = next(run for run in runs if run.name == args.baseline)
            changes = [compare_runs(baseline, candidate) for candidate in runs if candidate is not baseline]
        write_reports(args.output, reports(plan, runs, args.baseline, changes))
    except (InputError, OSError, UnicodeError) as error:
        parser.exit(2, f'{error}\n')

    for run in runs:
        counts = tally(run)
        print(f'{run.name}: {counts["pass"]} pass, {counts["fail"]} fail, {counts["blocked"]} blocked')
    print(args.output.resolve())
    return exit_status(runs, changes, args.gate)


if __name__ == '__main__':
    raise SystemExit(main())
