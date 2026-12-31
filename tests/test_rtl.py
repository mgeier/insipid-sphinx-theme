"""Render a nested page using Sphinx's real basic layout."""

from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class RootTag(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == 'html':
            self.attrs = dict(attrs)


class ReadingDirectionTest(unittest.TestCase):
    def render(self, **options):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / 'doc'
            out = root / 'html'
            (src / 'chapter').mkdir(parents=True)
            (src / 'conf.py').write_text(
                "project = 'Test'\n"
                "language = 'ar'\n"
                "extensions = ['insipid_sphinx_theme']\n"
                "html_theme = 'insipid'\n"
                f"html_theme_options = {options!r}\n",
                encoding='utf-8')
            (src / 'index.rst').write_text(
                'Guide\n=====\n\n.. toctree::\n\n   chapter/page\n',
                encoding='utf-8')
            (src / 'chapter/page.rst').write_text(
                'Example\n=======\n', encoding='utf-8')
            subprocess.run([sys.executable, '-m', 'sphinx', '-W', '-q',
                            str(src), str(out)], check=True)
            parser = RootTag()
            page = out / 'chapter/page.html'
            parser.feed(page.read_text(encoding='utf-8'))
            return parser.attrs

    def test_direction_preserves_basic_layout_attributes(self):
        default = self.render()
        self.assertNotIn('dir', default)
        self.assertEqual(default['lang'], 'ar')
        self.assertEqual(self.render(is_rtl=True), dict(default, dir='rtl'))
        self.assertEqual(self.render(is_rtl='false'), default)
