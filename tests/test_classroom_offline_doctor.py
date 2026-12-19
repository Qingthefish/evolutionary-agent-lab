import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from scripts import classroom


class OfflineDoctorTests(unittest.TestCase):
    def test_offline_doctor_checks_local_configuration_only(self):
        config = {'model': 'fixture', 'docker_host': 'unix:///tmp/missing.sock'}
        with (patch.object(classroom, 'settings', return_value=config),
              patch.object(classroom, 'credential', return_value=None),
              patch.object(classroom, 'api_reachable') as probe,
              redirect_stdout(io.StringIO()) as output):
            classroom.main(['doctor', '--offline'])
        probe.assert_not_called()
        report = json.loads(output.getvalue())
        self.assertEqual(report['new_model_requests'], 0)
        self.assertNotIn('hkgai_reachable', report)

    def test_default_doctor_keeps_connectivity_check(self):
        config = {'model': 'fixture', 'docker_host': 'unix:///tmp/missing.sock'}
        with (patch.object(classroom, 'settings', return_value=config),
              patch.object(classroom, 'credential', return_value=None),
              patch.object(classroom, 'api_reachable', return_value={'ok': True}) as probe,
              redirect_stdout(io.StringIO()) as output):
            classroom.main(['doctor'])
        probe.assert_called_once_with(config)
        self.assertTrue(json.loads(output.getvalue())['hkgai_reachable']['ok'])
