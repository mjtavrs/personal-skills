import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from claude_adapter import run_adapter, report_from_result


class ClaudeAdapterTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.config = self.root / 'config'; self.config.mkdir()
        self.evidence = self.root / 'evidence'; self.evidence.mkdir()
        self.executable = Path(sys.executable).resolve()

    def call(self, role, runner, max_turns=12):
        return run_adapter(role, self.executable, self.config, {'role': role, 'evidenceDirectory': str(self.evidence)}, max_turns, runner)

    def result(self, role):
        return dict(type='result', subtype='success', is_error=False, permission_denials=[], structured_output=dict(status='done' if role == 'developer' else 'pass', findings=[], summary='synthetic'))

    def test_reviewer_tools_and_private_result(self):
        def runner(args, **kwargs):
            self.assertEqual(args[args.index('--tools')+1], 'Read,Grep,Glob')
            self.assertIn('--restricted', args); self.assertIn('--strict-mcp-config', args)
            self.assertIn('dontAsk', args); self.assertFalse(kwargs['shell'])
            self.assertEqual(kwargs['env']['CLAUDE_CONFIG_DIR'], str(self.config))
            kwargs['stdout'].write(json.dumps(self.result('reviewer')).encode())
            return SimpleNamespace(returncode=0)
        self.assertEqual(self.call('reviewer', runner)['status'], 'pass')
        self.assertEqual(len(list(self.evidence.glob('claude-reviewer-*/result.json'))), 1)

    def test_developer_narrow_tools_and_turns(self):
        def runner(args, **kwargs):
            self.assertEqual(args[args.index('--tools')+1], 'Read,Grep,Glob,Edit,Write')
            self.assertIn('acceptEdits', args); self.assertIn('none', args)
            self.assertEqual(args[args.index('--max-turns')+1], '3')
            kwargs['stdout'].write(json.dumps(self.result('developer')).encode())
            return SimpleNamespace(returncode=0)
        self.assertEqual(self.call('developer', runner, 3)['status'], 'done')

    def test_failed_or_denied_result_rejected(self):
        for change in [dict(is_error=True), dict(subtype='error_max_turns'), dict(permission_denials=[{'tool_name':'Write'}])]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                report_from_result('reviewer', {**self.result('reviewer'), **change})

    def test_missing_structured_output_and_findings_rejected(self):
        for output in [None, dict(status='pass', findings=['F1'], summary='x'), dict(status='fail', findings=[], summary='x')]:
            with self.subTest(output=output), self.assertRaises(ValueError):
                report_from_result('reviewer', {**self.result('reviewer'), 'structured_output':output})

    def test_cli_failure_and_invalid_turn_budget(self):
        with self.assertRaisesRegex(ValueError,'Claude failed'):
            self.call('developer', lambda *a, **k: SimpleNamespace(returncode=1))
        with self.assertRaisesRegex(ValueError,'turn budget'):
            self.call('developer', lambda *a, **k: self.fail('Must not launch'), 0)

    def test_no_opt_in_never_executes(self):
        cmd = [sys.executable, str(Path(__file__).with_name('claude_adapter.py')), '--role','developer','--claude',str(self.executable),'--claude-config-dir',str(self.config)]
        p = subprocess.run(cmd, input='{}', text=True, capture_output=True, timeout=5)
        self.assertEqual(p.returncode,2); self.assertIn('authorization required',p.stderr)
        self.assertEqual(list(self.evidence.iterdir()),[])


if __name__ == '__main__':
    unittest.main()
