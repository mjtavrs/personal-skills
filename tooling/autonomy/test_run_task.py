import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('run_task.py')


def command(code):
    return [sys.executable, '-c', code]


class ControllerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'project'
        self.root.mkdir()
        self.output = self.root.parent / 'evidence'
        self.config = self.root / 'task.json'
        (self.root / 'criteria.txt').write_text('Value must be ok.', encoding='utf-8')
        (self.root / 'source.txt').write_text('bad', encoding='utf-8')
        self.data = dict(version=1, tier='T2', task='Synthetic correction', maxCorrections=3, maxSeconds=30, stepSeconds=5,
                         criteria='criteria.txt', protected=[], editable=['source.txt'],
                         developer=command("import json,sys; from pathlib import Path; p=json.load(sys.stdin); Path('source.txt').write_text('ok' if p['correction'] else 'bad'); print(json.dumps({'status':'done'}))"),
                         reviewer=command("import json; print(json.dumps({'status':'pass','findings':[]}))"),
                         checks={'target':command("from pathlib import Path; import sys; sys.exit(Path('source.txt').read_text()!='ok')"), 'full-extra':command('print("extra check")')}, iteration=['target'])

    def launch(self, execute=True):
        self.config.write_text(json.dumps(self.data), encoding='utf-8')
        args = [sys.executable, str(SCRIPT), str(self.root), str(self.config), str(self.output)]
        if execute:
            args.append('--execute')
        process = subprocess.run(args, capture_output=True, text=True, timeout=20)
        return process.returncode, json.loads(process.stdout)

    def test_preview_has_no_side_effects(self):
        code, report = self.launch(False)
        self.assertEqual((code, report['status']), (0, 'preview'))
        self.assertFalse(self.output.exists())
        self.assertEqual((self.root / 'source.txt').read_text(), 'bad')

    def test_correction_then_full_checks_and_review(self):
        code, report = self.launch()
        self.assertEqual((code, report['status'], report['corrections']), (0, 'ready_for_human_review', 1))
        self.assertFalse(report['releaseApproved'])
        self.assertEqual([e['role'] for e in report['events']], ['developer', 'check-target', 'developer', 'check-target', 'check-target', 'check-full-extra', 'reviewer'])
        self.assertEqual(json.loads((self.output / 'summary.json').read_text()), report)

    def test_repeated_failure_stops(self):
        self.data['developer'] = command("print('{\"status\":\"done\"}')")
        code, report = self.launch()
        self.assertEqual((code, report['corrections']), (2, 1))
        self.assertIn('Repeated failure', report['reason'])

    def test_zero_correction_budget(self):
        self.data['maxCorrections'] = 0
        code, report = self.launch()
        self.assertEqual((code, report['corrections']), (2, 0))
        self.assertIn('Correction limit', report['reason'])

    def test_protected_input_change_blocks(self):
        self.data['developer'] = command("from pathlib import Path; Path('criteria.txt').write_text('changed'); print('{\"status\":\"done\"}')")
        code, report = self.launch()
        self.assertEqual(code, 2)
        self.assertIn('Protected input changed', report['reason'])
        self.assertEqual(len(report['events']), 1)

    def test_full_check_failure_never_ready(self):
        self.data['checks']['full-extra'] = command('raise SystemExit(2)')
        code, report = self.launch()
        self.assertEqual(code, 2)
        self.assertIn('Check blocked: full-extra', report['reason'])
        self.assertNotIn('reviewer', [e['role'] for e in report['events']])

    def test_review_finding_repeated(self):
        self.data['reviewer'] = command("print('{\"status\":\"fail\",\"findings\":[\"F-1\"]}')")
        code, report = self.launch()
        self.assertEqual(code, 2)
        self.assertIn('review-F-1', report['reason'])

    def test_reviewer_mutation_blocks(self):
        self.data['reviewer'] = command("from pathlib import Path; Path('source.txt').write_text('changed'); print('{\"status\":\"pass\",\"findings\":[]}')")
        code, report = self.launch()
        self.assertEqual(code, 2)
        self.assertIn('reviewer modified', report['reason'])

    def test_invalid_adapter_output_blocks(self):
        self.data['developer'] = command("print('not json')")
        code, report = self.launch()
        self.assertEqual(code, 2)
        self.assertEqual(len(report['events']), 1)

    def test_timeout_blocks(self):
        self.data['stepSeconds'] = 1
        self.data['developer'] = command('import time; time.sleep(5)')
        code, report = self.launch()
        self.assertEqual(code, 2)
        self.assertIn('timed out', report['reason'])

    def test_t3_never_executes(self):
        self.data['tier'] = 'T3'
        code, report = self.launch()
        self.assertEqual(code, 2)
        self.assertIn('T3', report['reason'])
        self.assertFalse(self.output.exists())

    def test_existing_evidence_directory_not_overwritten(self):
        self.output.mkdir()
        (self.output / 'summary.json').write_text('keep')
        code, report = self.launch()
        self.assertEqual(code, 2)
        self.assertEqual((self.output / 'summary.json').read_text(), 'keep')


if __name__ == '__main__':
    unittest.main()
