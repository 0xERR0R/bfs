import re

CANTONS = set('AG AI AR BE BL BS FR GE GL GR JU LU NE NW OW SG SH SO SZ TG TI UR VD VS ZG ZH'.split())
FIELDS = ('bfs', 'municipality', 'canton')


def validate(rows):
    seen = set()
    for row in rows:
        if (set(row) != set(FIELDS) or not re.fullmatch(r'[1-9][0-9]*', row['bfs'] or '')
                or not (row['municipality'] or '').strip() or row['canton'] not in CANTONS):
            raise ValueError(f'Invalid municipality: {row}')
        if row['bfs'] in seen:
            raise ValueError(f'Duplicate BFS number: {row["bfs"]}')
        seen.add(row['bfs'])
    if {r['canton'] for r in rows} != CANTONS:
        raise ValueError('Snapshot does not cover all 26 cantons')
