"""The offline probe must keep all scanner and fixture data private."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
from subprocess import CompletedProcess
import tempfile
import unittest
from unittest.mock import patch

import evaluate_gitleaks as probe


class ReportPrivacyTests(unittest.TestCase):
    def test_only_completion_and_count_on_stdout(self):
        row = dict(id='sample-a', text='example', stratum='demo', gold=[[0, 7, 'secret']])
        match = dict(StartLine=1, EndLine=1, StartColumn=1, EndColumn=7,
                     Match='example', Secret='example', RuleID='sample-rule')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            binary = root / 'scanner'
            binary.touch()
            (root / 'config').mkdir()
            (root / 'config/gitleaks.toml').touch()
            output = root / 'report.json'
            argv = ['probe', '--binary', str(binary), '--source', directory,
                    '--corpus', directory, '--output', str(output)]
            stdout, stderr = io.StringIO(), io.StringIO()
            response = CompletedProcess([], 0, stdout=json.dumps([match]))
            with (patch('sys.argv', argv),
                  patch.object(probe, 'load_corpus', return_value=([row], {})),
                  patch.object(probe.subprocess, 'check_output', side_effect=[probe.REVISION, '']),
                  patch.object(probe.subprocess, 'run', return_value=response),
                  redirect_stdout(stdout), redirect_stderr(stderr)):
                old_mask = os.umask(0)
                try:
                    probe.main()
                finally:
                    os.umask(old_mask)
                with self.assertRaises(ValueError):
                    probe.main()
            self.assertEqual(json.loads(stdout.getvalue()), {'status': 'complete', 'excerpts': 1})
            self.assertEqual(stderr.getvalue(), '')
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            report = json.loads(output.read_text())
            self.assertEqual(report['rule_counts'], {'sample-rule': 1})
            self.assertEqual(report['quality_secret_only']['overall']['tp'], 1)
