"""Static checks on the site files (no browser, no network)."""
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGE = (ROOT / 'sub-checker' / 'index.html').read_text(encoding='utf-8')


class SiteTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'node is not installed')
    def test_inline_scripts_parse(self):
        scripts = re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*application/ld\+json)[^>]*>(.*?)</script>', PAGE, re.S)
        self.assertTrue(scripts)
        for body in scripts:
            with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
                f.write(body)
            r = subprocess.run(['node', '--check', f.name], capture_output=True, text=True)
            pathlib.Path(f.name).unlink()
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_back_to_top_arrow_points_up(self):
        # the icon is the right-pointing back arrow; -90deg turns it up, +90deg would point down
        self.assertIn('.totop.up svg{transform:rotate(-90deg)}', PAGE)

    def test_row_copy_feedback_is_drawn_from_state(self):
        self.assertIn("rowCopied.has(i.url)?IC.tick:IC.copy", PAGE)
        self.assertIn('return true}catch(e){askCopy(t);return false}', PAGE)


if __name__ == '__main__':
    unittest.main()
