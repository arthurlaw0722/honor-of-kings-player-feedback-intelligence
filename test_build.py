from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import build

class BriefTest(unittest.TestCase):
    def setUp(self):
        self.rows=build.read_snapshot(build.ROOT/'review_snapshot.csv')

    def test_snapshot_and_conservation(self):
        self.assertEqual(len(self.rows),100)
        self.assertEqual(len({r['review_key'] for r in self.rows}),100)
        for k,v in build.summary(self.rows)['topics'].items():
            self.assertEqual(v, sum(build.summary([r for r in self.rows if r['storefront']==m])['topics'].get(k,0) for m in ('US','UK')))

    def test_manual_findings_and_report(self):
        self.assertEqual(sum(r['commerce_audit']=='Payment friction' for r in self.rows),1)
        self.assertEqual(sum(r['commerce_audit']=='Price / value' for r in self.rows),1)
        page=build.render(self.rows)
        self.assertNotIn('@@',page)
        self.assertIn('100 unique reviews',page)
        self.assertEqual(page,(build.ROOT/'Honor-of-Kings-Player-Feedback.html').read_text())

    def test_duplicate_validation(self):
        source=(build.ROOT/'review_snapshot.csv').read_text()
        with TemporaryDirectory() as d:
            f=Path(d)/'sample.csv'
            f.write_text(source+source.splitlines()[1]+'\n')
            with self.assertRaisesRegex(ValueError,'Duplicate'):
                build.read_snapshot(f)
