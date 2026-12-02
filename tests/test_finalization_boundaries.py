"""Independent review of proposal visibility and fixed-endpoint credential custody."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from agent_lab.core import WorkflowError
from agent_lab.tui.controller import ControlCenter
from scripts import classroom


class ReviewVisibilityTests(unittest.TestCase):
    def test_proposal_warnings_cannot_read_another_humans_private_task(self):
        with tempfile.TemporaryDirectory() as directory:
            center = ControlCenter(Path(directory) / 'state', human='observer')
            try:
                def setup(b):
                    b.workflow.register_actor('owner', 'human')
                    chat = b.workflow.create_chat('private', ['owner', 'writer'])
                    task = b.workflow.create_task(chat, 'owner', 'writer', 'Private draft')
                    b.workflow._event(task, 'writer', 'completion_proposed', {
                        'mentioned_files_missing': ['private-budget.md']})
                    return task
                task = center.call(setup)
                with self.assertRaises(WorkflowError):
                    center.proposal_warnings(task)
            finally:
                center.close()


class ReachabilityCredentialTests(unittest.TestCase):
    def test_fixed_endpoint_probe_refuses_redirect_without_forwarding_credential(self):
        received = []
        class Destination(BaseHTTPRequestHandler):
            def do_GET(self):
                received.append(self.headers.get('Authorization'))
                self.send_response(200); self.end_headers()
            def log_message(self, *args): pass
        target = ThreadingHTTPServer(('127.0.0.1', 0), Destination)
        class Redirect(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(302)
                self.send_header('Location', f'http://127.0.0.1:{target.server_port}/models')
                self.end_headers()
            def log_message(self, *args): pass
        origin = ThreadingHTTPServer(('127.0.0.1', 0), Redirect)
        for server in (target, origin):
            threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with patch('scripts.classroom.credential', return_value='synthetic-secret'), patch(
                'agent_lab.hkgai.HKGAIHTTP.endpoint',
                f'http://127.0.0.1:{origin.server_port}/chat/completions'):
                result = classroom.api_reachable({})
            self.assertEqual(received, [], 'A fixed-endpoint probe must never forward the credential')
            self.assertFalse(result['ok'])
            self.assertEqual(result['http_status'], 302)
        finally:
            for server in (origin, target):
                server.shutdown(); server.server_close()


if __name__ == '__main__':
    unittest.main()
