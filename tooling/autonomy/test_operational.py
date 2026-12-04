import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

from codex_adapter import run_adapter, validate_report
from operational import compile_contract
from run_task import Blocked

SCRIPT = Path(__file__).with_name('operational.py')


def cmd(code):
    return [sys.executable, '-c', code]


class OperationalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.root = self.home / 'project'
        self.root.mkdir()
        self.contract = self.home / 'contract.json'
        for name, content in [('criteria.txt', 'Value must be ok.'), ('test.txt', 'fixed'), ('source.txt', 'bad')]:
            (self.root / name).write_text(content, encoding='utf-8')
        self.proposal = dict(tier='T2', task='Synthetic correction', criteria='criteria.txt', editable=['source.txt'], protected=[])
        self.policy = dict(version=1, protected=['test.txt'],
                           developer=cmd("import json,sys; from pathlib import Path; p=json.load(sys.stdin); Path('source.txt').write_text('ok' if any('evidenceDirectory' in f for f in p['failures']) else 'bad'); print(json.dumps({'status':'done'}))"),
                           reviewer=cmd("print('{\"status\":\"pass\",\"findings\":[]}')"),
                           checks={'target':cmd("from pathlib import Path; import sys; sys.exit(Path('source.txt').read_text()!='ok')"), 'extra':cmd('print(1)')},
                           budgets={'T2':{'maxCorrections':0, 'maxSeconds':30, 'stepSeconds':5}})

    def generate(self):
        return compile_contract(self.root, self.proposal, self.policy, self.contract)

    def invoke(self, action, name, *extra):
        proc = subprocess.run([sys.executable, str(SCRIPT), action, str(self.root), str(self.contract), str(self.home / name), *extra], capture_output=True, text=True, timeout=25)
        return proc.returncode, json.loads(proc.stdout)

    def blocked(self):
        self.generate()
        code, report = self.invoke('run','first','--execute')
        self.assertEqual((code, report['resumable'], report['totalDeveloperAttempts']), (2, True, 1))
        return self.home / 'first' / 'checkpoint.json'

    def resume_args(self, cp):
        return ['--checkpoint',str(cp),'--reason','Reviewed failure and approved correction','--confirm-stopped','--corrections','1']

    def test_compiler_uses_reviewed_commands_and_fallback(self):
        self.proposal['iteration'] = ['unknown']
        data = self.generate()
        self.assertEqual(data['iteration'], ['target','extra'])
        self.assertEqual(data['developer'], self.policy['developer'])
        self.assertEqual(data['protected'], ['test.txt'])
        self.assertEqual(data['maxCorrections'], 0)
        with self.assertRaises(Blocked): self.generate()

    def test_policy_default_and_proposal_command_rejected(self):
        self.policy.pop('budgets')
        self.proposal['developer'] = ['untrusted']
        with self.assertRaises(Blocked): self.generate()
        self.proposal.pop('developer')
        self.proposal['tier'] = 'T1'
        self.assertEqual(self.generate()['maxSeconds'], 600)

    def test_preview_resume_and_replay(self):
        cp = self.blocked()
        args = self.resume_args(cp)
        code, preview = self.invoke('resume','second',*args)
        self.assertEqual((code, preview['status']), (0,'preview'))
        self.assertFalse((cp.parent / 'resume.claimed').exists())
        code, report = self.invoke('resume','second',*args,'--execute')
        self.assertEqual((code, report['status'], report['totalDeveloperAttempts']), (0,'ready_for_human_review',2))
        self.assertFalse(report['releaseApproved'])
        self.assertTrue(report['previous']['sha256'])
        (self.root / 'source.txt').write_text('bad', encoding='utf-8')
        code, report = self.invoke('resume','third',*args,'--execute')
        self.assertEqual(code,2)
        self.assertIn('already consumed',report['reason'])

    def test_resume_drift_blocks(self):
        cp = self.blocked()
        (self.root / 'criteria.txt').write_text('changed', encoding='utf-8')
        code, report = self.invoke('resume','second',*self.resume_args(cp),'--execute')
        self.assertEqual(code,2)
        self.assertIn('drift',report['reason'])
        self.assertFalse((self.home / 'second').exists())

    def test_protected_mutation_not_resumable(self):
        self.policy['developer'] = cmd("from pathlib import Path; Path('criteria.txt').write_text('changed'); print('{\"status\":\"done\"}')")
        self.generate()
        code, report = self.invoke('run','first','--execute')
        self.assertEqual((code, report['resumable']), (2,False))
        self.assertIn('Protected input changed', report['reason'])

    def test_t3_rejected(self):
        self.proposal['tier'] = 'T3'
        with self.assertRaises(Blocked): self.generate()

    def test_codex_adapter_mocked_cli(self):
        executable = Path(sys.executable).resolve()
        evidence = self.home / 'logs'; evidence.mkdir()
        def runner(args, **kwargs):
            self.assertIn('read-only', args)
            self.assertIn('agents.enabled=false', args)
            self.assertIn('--json', args)
            self.assertFalse(kwargs['shell'])
            self.assertEqual(kwargs['env']['CODEX_HOME'], str(self.home))
            Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(dict(status='pass',findings=[],summary='fixture')), encoding='utf-8')
            kwargs['stdout'].write(b'{"type":"turn.completed"}\n')
            return SimpleNamespace(returncode=0)
        report = run_adapter('reviewer', executable, self.home, {'role':'reviewer','evidenceDirectory':str(evidence)}, runner)
        self.assertEqual(report['status'],'pass')
        self.assertEqual(len(list(evidence.glob('*/events.jsonl'))),1)

    def test_codex_developer_and_failed_cli(self):
        executable = Path(sys.executable).resolve()
        evidence = self.home / 'logs'; evidence.mkdir()
        def runner(args, **kwargs):
            self.assertIn('workspace-write', args)
            return SimpleNamespace(returncode=1)
        with self.assertRaisesRegex(ValueError, 'Codex failed'):
            run_adapter('developer', executable, self.home, {'role':'developer','evidenceDirectory':str(evidence)}, runner)

    def test_codex_invalid_report(self):
        with self.assertRaises(ValueError): validate_report('reviewer',dict(status='pass',findings=['x'],summary=''))
        with self.assertRaises(ValueError): validate_report('developer',dict(status='pass',findings=[],summary=''))


if __name__ == '__main__':
    unittest.main()
