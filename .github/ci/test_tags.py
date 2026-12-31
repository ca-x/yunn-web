import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import tags


class Discovery(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env = patch.dict(os.environ, RUNNER_TEMP=directory.name, WATCH='no', MODE='publish',
                         TAG='core-v0.3.23', EXPECTED='b'*40, GITHUB_OUTPUT=directory.name+'/output')
        env.start()
        self.addCleanup(env.stop)
        Path(directory.name, 'tags').write_text(''.join(
            f'{sha*40} refs/tags/{tag}\n' for sha, tag in [
                ('a','core-v0.3.23'), ('b','core-v0.3.23^{}'), ('b','server-v0.3.24'),
                ('b','bridge-v0.3.25'), ('b','desktop-v0.3.26'), ('b','server-v0.3.22'),
                ('b','core-v0.3.27/foo'), ('b','server-v0.3.28;echo')]))

    def test_identity(self):
        tags.main()
        self.assertIn('revision='+'b'*40, Path(os.environ['GITHUB_OUTPUT']).read_text())
        for override in [dict(EXPECTED='a'*40),dict(TAG='server-v0.3.22'),dict(TAG='main')]:
            with patch.dict(os.environ, override), self.assertRaises(SystemExit):
                tags.main()

    def test_macos_only(self):
        with patch.dict(os.environ, MODE='build-macos'):
            with self.assertRaises(SystemExit):
                tags.main()
            with patch.dict(os.environ, TAG='desktop-v0.3.26'):
                tags.main()
            self.assertIn('lane=desktop', Path(os.environ['GITHUB_OUTPUT']).read_text())

    @patch('tags.subprocess.run')
    @patch('tags.subprocess.check_output')
    def test_watch(self, api, dispatch):
        api.side_effect = ['[{"workflow_runs":[{"display_title":"publish core-v0.3.23"}]}]',
                           '[[{"name":"image-v0.3.24"},{"name":"bridge-v0.3.25"}]]']
        with patch.dict(os.environ, WATCH='yes'):
            tags.main()
        dispatch.assert_called_once()
        self.assertIn('tag=desktop-v0.3.26', dispatch.call_args.args[0])
        self.assertIn('revision='+'b'*40, dispatch.call_args.args[0])
