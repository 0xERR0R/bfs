import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from scripts.build import render


class PageParser(HTMLParser):
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('script', 'img') and 'src' in attrs or tag == 'link' and attrs.get('rel') == 'stylesheet':
            raise AssertionError('Unexpected external resource')


class BuildTests(unittest.TestCase):
    def test_self_contained_page(self):
        html = render(Path('data'))
        PageParser().feed(html)
        for expected in ['Municipality or BFS number', 'Zuchwil', json.loads(Path('data/snapshot.json').read_text())['date']]:
            self.assertIn(expected, html)
