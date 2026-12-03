import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from PIL import Image
from visual_compare import compare


class VisualTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.context = dict(screen='fixture', state='empty', browser='synthetic', platform='test', environment='fixture', viewport=[4, 4], dpr=1, theme='light', locale='en', seed='v1')
        self.base = self.packet('base', approved=True)
        self.actual = self.packet('actual')

    def packet(self, name, approved=False, changed=False):
        image_path = self.root / (name + '.png')
        image = Image.new('RGBA', (4, 4), 'white')
        if changed:
            image.putpixel((0, 0), (255, 255, 255, 0))
        image.save(image_path)
        digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
        packet = dict(version=1, revision=name, context=self.context, image=dict(path=image_path.name, sha256=digest))
        if approved:
            packet.update(approval=dict(status='approved', revision=name, sha256=digest, by='synthetic test only'), maxChangedPixels=0, channelTolerance=0)
        path = self.root / (name + '.json')
        path.write_text(json.dumps(packet), encoding='utf-8')
        return path

    def alter(self, path, mutate):
        data = json.loads(path.read_text())
        mutate(data)
        path.write_text(json.dumps(data), encoding='utf-8')

    def test_identical(self):
        self.assertEqual(compare(self.base, self.actual)['status'], 'pass')

    def test_alpha_difference_and_diff_no_overwrite(self):
        actual = self.packet('changed', changed=True)
        diff = self.root / 'diff.png'
        result = compare(self.base, actual, diff)
        self.assertEqual((result['status'], result['changedPixels']), ('fail', 1))
        self.assertTrue(diff.is_file())
        with self.assertRaises(FileExistsError):
            compare(self.base, actual, diff)

    def test_approved_tolerance(self):
        actual = self.packet('changed', changed=True)
        self.alter(self.base, lambda d: d.update(maxChangedPixels=1))
        self.assertEqual(compare(self.base, actual)['status'], 'pass')

    def test_context_mismatch(self):
        self.alter(self.actual, lambda d: d['context'].update(browser='different'))
        with self.assertRaisesRegex(ValueError, 'context mismatch'):
            compare(self.base, self.actual)

    def test_hash_mismatch(self):
        (self.root / 'actual.png').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            compare(self.base, self.actual)

    def test_unapproved_baseline(self):
        self.alter(self.base, lambda d: d['approval'].update(status='draft'))
        with self.assertRaisesRegex(ValueError, 'not approved'):
            compare(self.base, self.actual)

    def test_traversal_and_dimensions(self):
        self.alter(self.actual, lambda d: d['image'].update(path='../actual.png'))
        with self.assertRaisesRegex(ValueError, 'path'):
            compare(self.base, self.actual)
        self.actual = self.packet('actual')
        self.alter(self.actual, lambda d: d['context'].update(viewport=[8, 8]))
        with self.assertRaisesRegex(ValueError, 'dimensions'):
            compare(self.base, self.actual)

    def test_cli_exit_codes(self):
        script = Path(__file__).with_name('visual_compare.py')
        def run(actual):
            return subprocess.run([sys.executable, str(script), str(self.base), str(actual)], capture_output=True, text=True)
        self.assertEqual(run(self.actual).returncode, 0)
        self.assertEqual(run(self.packet('changed', changed=True)).returncode, 1)
        self.assertEqual(run(self.root / 'missing.json').returncode, 2)


if __name__ == '__main__':
    unittest.main()
