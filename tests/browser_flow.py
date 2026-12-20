"""Optional local DOM check. Run from the project root with Node 22+ and Python 3.12+.

    npm install --prefix runs/dom --ignore-scripts --no-audit --no-fund jsdom@26.1.0
    NODE_PATH="$PWD/runs/dom/node_modules" python -m tests.browser_flow

The client uses a loopback test server and a temporary database. Only the model
responses and input fixtures are scripted. There are no live calls or GUI tests.
"""
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from tests.test_completion_lifecycle import reply
from tests.test_web_platform import HKGAIHTTP, WebPlatformTests, source


def main():
    case = WebPlatformTests()
    try:
        case.setUp()
        case.mid_test_archive()
        old, meta = case.service.scene(case.fixture('delegation'))
        (old / 'web.json').write_text(json.dumps(dict(meta, title='Older model fixture', model='previous')))
        for kind, title in [('approval', 'Approval fixture'), ('delegation', 'Question fixture')]:
            location, meta = case.service.scene(case.fixture(kind))
            (location / 'web.json').write_text(json.dumps(dict(meta, title=title)))
        folder = source(case.base / 'package')
        replies = [
            reply(('ask_human', {'prompt': 'Choose **A** or **B** for result.md?'})),
            reply(('create_text', {'path': 'result.md', 'content': '# B\n\n<img src=x onerror=alert(1)>\n'})),
            reply(('read_text', {'path': 'result.md'})),
            reply(('submit_for_verification', {'summary': 'Stored B in result.md and read the file.'})),
            *(reply(('list_files', {})) for _ in range(5)),
        ]

        def run(readonly):
            case.service.read_only = readonly
            args = dict(url=case.server.origin, auth=case.server.access, readOnly=readonly, folder=str(folder))
            subprocess.run(['node', str(Path(__file__).with_suffix('.cjs'))],
                           input=json.dumps(args), text=True, check=True, timeout=55)

        with patch.object(HKGAIHTTP, '__call__', side_effect=replies) as provider:
            for inspect_only in (False, True):
                run(inspect_only)
                case.assertEqual(provider.call_count, len(replies))
            print('Scripted responses:', provider.call_count, 'Live API calls: 0')
    finally:
        case.doCleanups()


if __name__ == '__main__':
    main()
