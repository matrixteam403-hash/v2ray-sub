"""Integrity checks on the real README.md data (no network).

These guard the hand-edited list: every subscription link is an https URL inside a
code block, appears once (after the same canonical comparison the cleaner uses),
every GitHub repository a link points at is credited, and every counter in the
README (per section, total, repositories) already matches the content.
"""
import importlib.util
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('clean', ROOT / 'scripts' / 'clean_readme.py')
clean = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clean)

LINES = (ROOT / 'README.md').read_text(encoding='utf-8').splitlines(keepends=True)
LINKS = [u for _, u in clean.link_lines(LINES)]


def credits():
    start = next(i for i, l in enumerate(LINES) if l.startswith('## Sources and Credits'))
    end = next((i for i in range(start + 1, len(LINES)) if LINES[i].startswith('## ')), len(LINES))
    out = []
    for l in LINES[start:end]:
        m = clean.CREDIT.match(l.strip())
        if m:
            out.append(f'{m.group(1)}/{m.group(2)}'.lower())
    return out


class ReadmeDataTests(unittest.TestCase):
    def test_has_links(self):
        self.assertGreater(len(LINKS), 100)

    def test_links_are_https_without_spaces(self):
        bad = [u for u in LINKS if not re.fullmatch(r'https://\S+', u)]
        self.assertEqual(bad, [])

    def test_no_duplicate_links(self):
        seen, dups = set(), []
        for u in LINKS:
            k = clean.canon(u)
            if k in seen:
                dups.append(u)
            seen.add(k)
        self.assertEqual(dups, [])

    def test_every_linked_repository_is_credited(self):
        credited = set(credits())
        missing = sorted({clean.repo_of(u) for u in LINKS if clean.repo_of(u)} - credited)
        self.assertEqual(missing, [])

    def test_no_duplicate_credits(self):
        c = credits()
        self.assertEqual(len(c), len(set(c)))

    def test_counters_match_content(self):
        _, changed = clean.update_counts(LINES)
        self.assertEqual(changed, 0, 'per-section or total link counts are stale')
        _, changed = clean.update_repo_count(LINES)
        self.assertEqual(changed, 0, 'repository counts are stale')

    def test_total_equals_number_of_links(self):
        text = ''.join(LINES)
        m = re.search(r'\*\*(\d[\d,]*) free public', text)
        self.assertIsNotNone(m)
        self.assertEqual(int(m.group(1).replace(',', '')), len(LINKS))
        m = re.search(r'Show all (\d+) source repositories', text)
        self.assertEqual(int(m.group(1)), len(set(credits())))


if __name__ == '__main__':
    unittest.main()
