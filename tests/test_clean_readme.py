import base64
import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / 'scripts' / 'clean_readme.py'
spec = importlib.util.spec_from_file_location('clean', path)
clean = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clean)

class CleanerTests(unittest.TestCase):
    def test_protocol_and_base64_detection(self):
        config = b'vless://12345678-1234-1234-1234-123456789abc@example.com:443'
        self.assertEqual(clean.content_verdict(config), 'ok')
        self.assertEqual(clean.content_verdict(base64.b64encode(config)), 'ok')
    def test_empty_and_html(self):
        self.assertEqual(clean.content_verdict(b'  '), 'empty')
        self.assertEqual(clean.content_verdict(b'<html>error</html>'), 'noconfigs')
    def test_read_only_code_fences(self):
        lines = ['https://example.com/outside\n', '```\n', 'https://example.com/sub\n', '```\n']
        self.assertEqual(clean.link_lines(lines), [(2, 'https://example.com/sub')])
    def test_count_updates(self):
        lines = ['**2 free public subscriptions**\n','**2 links.**\n','```\n','https://example.com/sub\n','```\n']
        out, count = clean.update_counts(lines)
        self.assertEqual(count, 2)
        self.assertIn('**1 links.**', ''.join(out))
    def test_json_with_server(self):
        self.assertEqual(clean.content_verdict(b'{"outbounds":[{"server":"example.com","port":443}]}'), 'ok')

if __name__ == '__main__': unittest.main()
