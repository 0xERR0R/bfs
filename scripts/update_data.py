import argparse
import csv
import io
import json
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from scripts.dataset import FIELDS, validate


def source(day):
    stamp = date.fromisoformat(day).strftime('%d-%m-%Y')
    return f'https://www.agvchapp.bfs.admin.ch/api/communes/snapshot?date={stamp}'


def convert(raw):
    records = {}
    for r in csv.DictReader(io.StringIO(raw)):
        key = (r['Level'], r['HistoricalCode'])
        if key in records or key[0] not in {'1', '2', '3'} or not key[1]:
            raise ValueError(f'Invalid or duplicate register key: {key}')
        records[key] = r
    rows = []
    for r in records.values():
        if r['Level'] != '3' or int(r['BfsCode']) >= 9000:
            continue
        district = records['2', r['Parent']]
        canton = records['1', district['Parent']]
        rows.append(dict(bfs=r['BfsCode'], municipality=r['Name'], canton=canton['ShortName']))
    return sorted(rows, key=lambda row: int(row['bfs']))


def save(raw, day, destination):
    rows = convert(raw)
    validate(rows)
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination) as tmp:
        table, metadata = (Path(tmp) / n for n in ('municipalities.csv', 'snapshot.json'))
        with table.open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        metadata.write_text(json.dumps(dict(date=day, source=source(day), count=len(rows)), indent=2) + '\n', encoding='utf-8')
        for path in (table, metadata):
            path.replace(destination / path.name)
    print(f'Imported {len(rows)} municipalities for {day}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Import an official BFS municipality snapshot.')
    parser.add_argument('--date', default=datetime.now(ZoneInfo('Europe/Zurich')).date().isoformat())
    day = parser.parse_args().date
    with urlopen(source(day), timeout=30) as response:
        save(response.read().decode('utf-8-sig'), day, Path('data'))
