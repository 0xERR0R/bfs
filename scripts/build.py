import csv
import json
import shutil
from pathlib import Path
from string import Template

from scripts.dataset import validate
from scripts.update_data import source


def render(data):
    with (data / 'municipalities.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    validate(rows)
    compact_rows = [[row['bfs'], row['municipality'], row['canton']] for row in rows]
    meta = json.loads((data / 'snapshot.json').read_text(encoding='utf-8'))
    if source(meta['date']) != meta['source'] or meta['count'] != len(rows):
        raise ValueError('Snapshot metadata does not match the dataset')
    web = Path('web')
    def asset(name):
        return (web / name).read_text(encoding='utf-8')
    return Template(asset('page.html')).substitute(
        date=meta['date'], source=meta['source'], count=f'{len(rows):,}',
        styles=asset('style.css'), search=asset('search.js'), ui=asset('interface.js'),
        data=json.dumps(compact_rows, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c'))


if __name__ == '__main__':
    page = render(Path('data'))
    shutil.copytree('web/public', 'dist', dirs_exist_ok=True)
    Path('dist/index.html').write_text(page, encoding='utf-8')
