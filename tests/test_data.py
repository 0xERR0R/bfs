import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from scripts.dataset import CANTONS, validate
from scripts.update_data import convert, save


class DataTests(unittest.TestCase):
    def test_invalid_source_keys(self):
        header = 'HistoricalCode,BfsCode,Level,Parent,Name,ShortName\n'
        row = '6,11,1,,Solothurn,SO\n'
        for invalid in [row + row, row.replace(',1,', ',,')]:
            with self.assertRaises(ValueError):
                convert(header + invalid)

    def test_hierarchy(self):
        raw = 'HistoricalCode,BfsCode,Level,Parent,Name,ShortName\n7,2534,3,7,Zuchwil,Zuchwil\n7,11,2,6,District,District\n6,11,1,,Solothurn,SO\n8,9999,3,7,Lake,Lake\n'
        self.assertEqual(convert(raw), [dict(bfs='2534', municipality='Zuchwil', canton='SO')])

    def test_validation(self):
        rows = [dict(bfs=str(i), municipality='Example', canton=c) for i, c in enumerate(sorted(CANTONS), 1)]
        validate(rows)
        for invalid in [rows[:-1], rows + rows[:1]]:
            with self.assertRaises(ValueError):
                validate(invalid)

    def test_failed_import_preserves_snapshot(self):
        with TemporaryDirectory() as d:
            paths = [Path(d) / n for n in ('municipalities.csv', 'snapshot.json')]
            for path in paths:
                path.write_bytes(b'previous')
            with self.assertRaises(ValueError):
                save('', '2026-12-11', Path(d))
            self.assertEqual([p.read_bytes() for p in paths], [b'previous'] * 2)
