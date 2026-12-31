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
    def test_counts_after_section_emptied(self):
        lines = ['**2 links.**\n','```\n','https://example.com/a\n','```\n','\n','**1 links.**\n','\n','**2 free public links**\n']
        out, changed = clean.update_counts(lines)
        self.assertEqual(changed, 3)
        text = ''.join(out)
        self.assertIn('**1 links.**', text)
        self.assertIn('**0 links.**\n', text.split('\n\n', 1)[1])
        self.assertIn('**1 free public links**', text)
    def test_correct_counts_stay_unchanged(self):
        lines = ['**1 links.**\n','```\n','https://example.com/a\n','```\n','**1 free public links**\n']
        out, changed = clean.update_counts(lines)
        self.assertEqual(changed, 0)
        self.assertEqual(''.join(out), ''.join(lines))
    def test_empty_block_and_heading_removed(self):
        lines = ['# T\n','\n','## Sec\n','\n','```\n','```\n','\n','## Other\n','\ntext\n']
        out, count = clean.drop_empty_blocks(lines)
        self.assertEqual(count, 1)
        self.assertNotIn('## Sec', ''.join(out))
        self.assertIn('## Other', ''.join(out))
    def test_repo_count_updates(self):
        lines = ['**2 open-source GitHub repositories**\n','Show all 2 source repositories\n','\n','## Sources and Credits\n','- [A](https://github.com/a/b)\n','- [B](https://github.com/c/d)\n','- [C](https://github.com/e/f)\n']
        out, changed = clean.update_repo_count(lines)
        self.assertEqual(changed, 2)
        self.assertIn('**3 open-source GitHub repositories**', ''.join(out))
        self.assertIn('Show all 3 source repositories', ''.join(out))
    def test_duplicate_url_forms_removed(self):
        lines = ['```\n',
                 'https://raw.githubusercontent.com/A/B/main/sub.txt\n',
                 'https://raw.githubusercontent.com/a/b/refs/heads/main/sub.txt\n',
                 'https://github.com/A/B/blob/main/sub.txt\n',
                 'https://raw.githubusercontent.com/A/B/main/other.txt\n',
                 '```\n']
        out, n = clean.drop_duplicates(lines)
        self.assertEqual(n, 2)
        self.assertEqual(clean.link_lines(out), [(1, 'https://raw.githubusercontent.com/A/B/main/sub.txt'),
                                                 (2, 'https://raw.githubusercontent.com/A/B/main/other.txt')])
    def test_path_case_is_kept_distinct(self):
        self.assertNotEqual(clean.canon('https://raw.githubusercontent.com/a/b/main/Sub.txt'),
                            clean.canon('https://raw.githubusercontent.com/a/b/main/sub.txt'))
    def test_mixed_fences(self):
        lines = ['~~~\n', '```\n', 'https://example.com/a\n', '~~~\n', 'https://example.com/out\n']
        self.assertEqual(clean.link_lines(lines), [(2, 'https://example.com/a')])
    def test_credits_pruned_only_for_repos_without_links(self):
        lines = ['```\n', 'https://raw.githubusercontent.com/keep/me/main/a.txt\n', '```\n',
                 '## Sources and Credits\n', '- [keep/me](https://github.com/keep/me)\n',
                 '- [gone/repo](https://github.com/gone/repo)\n', '- [other/repo](https://github.com/other/repo)\n',
                 '## Next\n']
        out, n = clean.prune_credits(lines, {'gone/repo', 'keep/me'})
        self.assertEqual(n, 1)
        text = ''.join(out)
        self.assertNotIn('gone/repo', text)
        self.assertIn('keep/me', text)
        self.assertIn('other/repo', text)

    def test_canon_preserves_branch_case(self):
        self.assertNotEqual(clean.canon('https://raw.githubusercontent.com/a/b/Main/sub.txt'),
                            clean.canon('https://raw.githubusercontent.com/a/b/main/sub.txt'))
        self.assertEqual(clean.canon('https://raw.githubusercontent.com/A/B/main/sub.txt'),
                         clean.canon('https://raw.githubusercontent.com/a/b/main/sub.txt'))
    def test_canon_does_not_unquote_path(self):
        self.assertNotEqual(clean.canon('https://raw.githubusercontent.com/a/b/main/a%2Bb.txt'),
                            clean.canon('https://raw.githubusercontent.com/a/b/main/a+b.txt'))
        self.assertNotEqual(clean.canon('https://raw.githubusercontent.com/a/b/main/a%2Fb.txt'),
                            clean.canon('https://raw.githubusercontent.com/a/b/main/a/b.txt'))
        self.assertEqual(clean.canon('https://example.com/a%2bb'),
                         clean.canon('https://EXAMPLE.com/a%2Bb'))
    def test_mixed_fences_in_counters_and_dates(self):
        lines = ['**9 links.**\n', '~~~\n', '```\n', 'https://example.com/a\n', '~~~\n',
                 '**9 free public links**\n', 'Last updated: 2020-01-01\n',
                 '~~~\n', '```\n', 'Last updated: 2020-01-01\n', '~~~\n']
        out, changed = clean.update_counts(lines)
        text = ''.join(out)
        self.assertIn('**1 links.**', text)
        self.assertIn('**1 free public links**', text)
        out, done = clean.bump_dates(out)
        text = ''.join(out)
        self.assertEqual(done, 1)
        self.assertEqual(text.count('2020-01-01'), 1)
        self.assertIn('```\nLast updated: 2020-01-01\n~~~', text)
    def test_duplicate_credits_deduped_and_not_counted_twice(self):
        lines = ['**9 open-source GitHub repositories**\n', 'Show all 9 source repositories\n',
                 '## Sources and Credits\n', '- [A](https://github.com/a/b)\n',
                 '- [a/b again](https://github.com/A/B)\n', '- [C](https://github.com/c/d)\n']
        out, removed = clean.dedupe_credits(lines)
        self.assertEqual(removed, 1)
        out, changed = clean.update_repo_count(out)
        text = ''.join(out)
        self.assertIn('**2 open-source GitHub repositories**', text)
        self.assertIn('Show all 2 source repositories', text)
        # even without dedupe first, the count itself uses unique repositories
        out2, _ = clean.update_repo_count(lines)
        self.assertIn('**2 open-source GitHub repositories**', ''.join(out2))

    def test_bump_dates_only_labelled_dates(self):
        lines = ['**Original snapshot: 2026/11/30.** On 2026/12/29 the list was refreshed.\n',
                 '**آخرین به‌روزرسانی: 2026/12/26**\n']
        out, done = clean.bump_dates(lines)
        self.assertEqual(done, 1)
        self.assertIn('2026/11/30', out[0])
        self.assertIn('2026/12/29', out[0])
        self.assertNotIn('2026/12/26', out[1])

if __name__ == '__main__': unittest.main()
