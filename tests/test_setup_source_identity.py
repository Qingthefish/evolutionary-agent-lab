"""Actual Git discovery must describe the selected source, never its parent."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.check_setup import Reproduction
from agent_lab.evaluation import official_export


class SetupSourceIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.addCleanup(self.temporary.cleanup)
        self.base=Path(self.temporary.name).resolve()
        # No model credentials, custom Git discovery/config or paid service exists
        # in this fixture's process environment.
        env={'PATH':os.environ.get('PATH',''), 'GIT_CONFIG_NOSYSTEM':'1',
             'GIT_CONFIG_GLOBAL':os.devnull,'GIT_TERMINAL_PROMPT':'0'}
        environment=patch.dict(os.environ,env,clear=True);environment.start();self.addCleanup(environment.stop)
        self.repository=self.base/'parent';self.repository.mkdir()
        self.git('init','-q')
        self.git('config','user.name','Synthetic setup fixture')
        self.git('config','user.email','fixture@agent-lab.invalid')
        self.git('config','commit.gpgsign','false')
        (self.repository/'README.txt').write_text('Committed fixture\n')
        self.git('add','README.txt');self.git('commit','-qm','Synthetic source identity')

    def git(self,*arguments):
        return subprocess.check_output(['git','-C',str(self.repository),*arguments],stderr=subprocess.DEVNULL)

    def test_nested_unversioned_archive_refuses_parent_before_reading_its_metadata(self):
        extracted=self.repository/'runs'/'candidate'/'source';extracted.mkdir(parents=True)
        (extracted/'README.txt').write_text('Source archive without .git\n')
        (self.repository/'private-presentation.txt').write_text('Parent-only personal material\n')
        reproduction=Reproduction(extracted,self.base/'output',timeout=10)
        with patch('scripts.check_setup.subprocess.run',wraps=subprocess.run) as command:
            reproduction.source_identity()
        source=reproduction.summary['source']
        self.assertEqual(source['repository'],str(extracted.resolve()))
        self.assertNotIn('head',source)
        self.assertEqual(source['version_control'],'unversioned')
        self.assertEqual(source['git_discovery'],'parent-repo-refused')
        self.assertNotIn('status_porcelain',source)
        self.assertNotIn('tracked_diff_sha256',source)
        self.assertNotIn('private-presentation',json.dumps(source))
        self.assertEqual([call.args[0] for call in command.call_args_list],
                         [['git','rev-parse','--show-toplevel']])

    def test_actual_selected_repository_still_records_its_own_head_and_tracked_diff(self):
        (self.repository/'README.txt').write_text('Edited fixture\n')
        reproduction=Reproduction(self.repository,self.base/'output',timeout=10)
        reproduction.source_identity()
        source=reproduction.summary['source']
        self.assertEqual(source['head'],self.git('rev-parse','HEAD').decode().strip())
        self.assertEqual(source['repository'],str(self.repository.resolve()))
        self.assertTrue(source['dirty'])
        self.assertIn(' M README.txt',source['status_porcelain'])
        self.assertEqual(source['tracked_diff_sha256'],hashlib.sha256(self.git('diff','--binary','HEAD','--')).hexdigest())

    def test_official_exporter_refuses_parent_git_identity_for_an_extracted_archive(self):
        extracted=self.repository/'runs/candidate/source';extracted.mkdir(parents=True)
        module=extracted/'agent_lab/evaluation/official_export.py';module.parent.mkdir(parents=True)
        module.write_text('# Synthetic exported source\n')
        with patch.object(official_export,'__file__',str(module)),patch.object(official_export.subprocess,'run',wraps=subprocess.run) as command:
            record=official_export._code_identity()
        self.assertIsNone(record['commit'])
        self.assertEqual(record['git_discovery'],'parent-repo-refused')
        self.assertEqual([call.args[0][-1] for call in command.call_args_list],['--show-toplevel'])
        self.assertEqual(record['source_sha256']['agent_lab/evaluation/official_export.py'],hashlib.sha256(module.read_bytes()).hexdigest())

    def test_official_exporter_can_identify_the_selected_git_root(self):
        module=self.repository/'agent_lab/evaluation/official_export.py'
        with patch.object(official_export,'__file__',str(module)):
            record=official_export._code_identity()
        self.assertEqual(record['git_discovery'],'selected-repository')
        self.assertEqual(record['commit'],self.git('rev-parse','HEAD').decode().strip())


if __name__=='__main__':unittest.main()
