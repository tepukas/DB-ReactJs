import csv
import re
from datetime import date
from pathlib import Path

from read_results import (annual_rows, stage_rows, tables, csv_rows,
                          clean, key, name, number, integer)

from read_battles import bracket_rows

ROOT = Path(__file__).parent
drivers, teams, stages, results, seasons, battles = {}, {}, {}, {}, {}, {}
report = []


# Vairuotojo vardo suvienodinimas
def driver_key(value):
    k = ''.join(c for c in key(value) if c.isalpha())

    if k == 'simonasvilcinkas':
        return 'simonasvilcinskas'

    return k


def get_id(items, value):
    if not value or key(value) in ('-', '0', 'individuali licencija', 'individuali'):
        return None

    k = driver_key(value) if items is drivers else clean(value).casefold()

    if items is drivers and k == 'simonasvilcinskas':
        value = 'Simonas Vilčinskas'

    if k not in items:
        items[k] = (len(items) + 1, clean(value))

    return items[k][0]


def stage_id(year, league, stage):
    k = (year, league, stage)

    if k not in stages:
        stages[k] = [len(stages) + 1, year, league, stage,
                     None, None, None, None, None]

    return stages[k][0]


def put_result(sid, driver, source, data):
    driver_id = get_id(drivers, driver)
    row = results.setdefault((sid, driver_id), {})

    for field, value in data.items():
        if field == 'team':
            field, value = 'team_id', get_id(teams, value)

        if value is not None:
            row[field] = value

    if data or not row.get('source_url'):
        row['source_url'] = source

    return driver_id


# Metinių rezultatų importavimas
def add_annual(year, league, url, driver, team, rank, points, scores):
    did = get_id(drivers, driver)

    if points is not None:
        record = (year, league, did)
        previous = seasons.get(record)

        if previous is None or (
                rank is not None and
                (previous[1] is None or rank < previous[1])
        ):
            seasons[record] = [get_id(teams, team), rank, points, url]

    for stage, (position, score) in scores.items():
        if (year, league, stage) in stages:
            put_result(stage_id(year, league, stage), driver, url, {
                'stage_position': position,
                'published_stage_points': score
            })


def import_annual(path, source, year, league, url):
    if path.suffix == '.csv':
        rows = []

        for r in csv_rows(path):
            scores = {}

            for i in range(1, 8):
                p = integer(r.get(f'stage{i}_place'))
                s = number(r.get(f'stage{i}_points'))

                if p is not None or s is not None:
                    scores[i] = (p, s)

            if name(r['driver']) and (number(r['season_points']) is not None or scores):
                rows.append((
                    r['driver'],
                    r['team'],
                    integer(r['season_place']),
                    number(r['season_points']),
                    scores
                ))
    else:
        rows = list(annual_rows([
            r for _, table in tables(path, source) for r in table
        ]))

    for row in rows:
        add_annual(year, league, url, *row)

    return len(rows)


# Etapų ir dvikovų rezultatų importavimas
def import_stage(path, source, sid, url):
    if path.suffix == '.csv' and source['type'] == 'battles':
        count = 0

        for r in csv_rows(path):
            pair = []

            for n in (1, 2):
                driver = name(r[f'driver{n}'])

                if driver:
                    pair.append(put_result(sid, driver, url, {
                        'start_number': clean(r[f'start_no{n}']).lstrip('#') or None,
                        'bracket_seed': integer(r[f'seed{n}'])
                    }))

            if pair and len(set(pair)) == len(pair):
                winner = drivers.get(driver_key(r['winner']), (None,))[0]

                battles[sid, r['round'], int(r['match_id'])] = [
                    pair[0],
                    pair[1] if len(pair) == 2 else None,
                    winner if winner in pair else None,
                    url
                ]

                count += 1

        return count

    pairs = []

    if path.suffix == '.csv':
        data = csv_rows(path)

        rows = list(stage_rows(
            [list(data[0])] + [list(x.values()) for x in data]
        )) if data else []

    else:
        rows = []
        pdf_rows = []

        for title, table in tables(path, source):
            if re.match(r'top\s*\d+', key(title)) or source['type'] == 'battles':
                pairs.extend(bracket_rows(table))
            elif path.suffix == '.pdf':
                pdf_rows.extend(table)
            else:
                rows.extend(stage_rows(table))

        rows.extend(stage_rows(pdf_rows))

        for round_name, match, a, b, winner, seeds in pairs:
            for driver, seed, start in seeds:
                put_result(sid, driver, url, {
                    'bracket_seed': seed,
                    'start_number': start or None
                })

            first = put_result(sid, a, url, {})
            second = put_result(sid, b, url, {}) if b else None
            won = put_result(sid, winner, url, {}) if winner else None

            if first != second:
                battles.setdefault(
                    (sid, round_name, match),
                    [first, second, won, url]
                )

    for driver, data in rows:
        put_result(sid, driver, url, data)

    return len(rows) + len(pairs)


# Etapo informacijos nuskaitymas
def stage_info(source):
    y = int(source['year'])
    l = source['league']
    n = int(source['stage'])

    row = stages[y, l, n]
    text = source['stage_or_group']

    m = re.search(
        r'(\d{4}-\d{2}-\d{2})(?:\s*[/–-]\s*(\d{2})(?:[/-](\d{2}))?)?',
        text
    )

    if m:
        try:
            start = date.fromisoformat(m[1])
            end = start

            if m[2]:
                end = date(
                    start.year,
                    int(m[3]) if m[3] else start.month,
                    int(m[2])
                )

            row[4:6] = [start.isoformat(), end.isoformat()]

        except ValueError:
            pass

    if m and ',' in text[m.end():]:
        row[6] = text[m.end():].split(',', 1)[1].strip(' )') or None

    row[8] = source['source_url']


def sql(value):
    if value is None:
        return 'NULL'

    if isinstance(value, str):
        return "N'" + value.replace("'", "''") + "'"

    return str(value)


def insert(out, table, columns, rows):
    rows = list(rows)

    for i in range(0, len(rows), 500):
        out.write(f'INSERT INTO {table} ({", ".join(columns)}) VALUES\n')

        out.write(',\n'.join(
            '(' + ', '.join(map(sql, r)) + ')'
            for r in rows[i:i + 500]
        ) + ';\n')


# SQL failo generavimas
def generate_sql():
    fields = (
        'team_id start_number bracket_seed qualification_run1 qualification_run2 '
        'published_best_score qualification_position qualification_points '
        'battle_position_from battle_position_to battle_points stage_position '
        'published_stage_points source_url'
    ).split()

    with (ROOT.parent / 'database' / 'data.sql').open(
            'w', encoding='utf-8-sig'
    ) as f:

        f.write('USE DriftLT;\nSET XACT_ABORT ON;\nBEGIN TRANSACTION;\n')

        for table in (
                'Battles', 'StageResults', 'SeasonResults', 'Stages',
                'Drivers', 'Teams', 'Organizers'
        ):
            f.write(f'DELETE FROM {table};\n')

        insert(f, 'Drivers',
               ['driver_id', 'full_name'],
               drivers.values())

        insert(f, 'Teams',
               ['team_id', 'team_name'],
               teams.values())

        insert(f, 'Organizers',
               ['organizer_id', 'organizer_name'],
               [(1, 'MB Cinkas')])

        insert(f, 'Stages',
               ['stage_id', 'season_year', 'league_code', 'stage_number',
                'start_date', 'end_date', 'location', 'organizer_id', 'source_url'],
               stages.values())

        insert(f, 'StageResults',
               ['stage_id', 'driver_id'] + fields,
               [(*k, *(r.get(field) for field in fields))
                for k, r in results.items()])

        insert(f, 'Battles',
               ['stage_id', 'round_name', 'match_number', 'first_driver_id',
                'second_driver_id', 'winner_driver_id', 'source_url'],
               [(*k, *r) for k, r in battles.items()])

        insert(f, 'SeasonResults',
               ['season_year', 'league_code', 'driver_id', 'team_id',
                'season_position', 'published_points', 'source_url'],
               [(*k, *r) for k, r in seasons.items()])

        f.write('COMMIT;\n')


def main():
    for r in csv_rows(ROOT / 'coverage.csv'):
        if 'ATŠAUKTAS' not in r['status']:
            stage_id(int(r['year']), r['league'], int(r['stage']))

    sources = csv_rows(ROOT / 'sources.csv')
    seen = set()

    for r in sorted(sources, key=lambda x: x['type'] != 'annual'):
        if not r['file'].startswith('input/') or r['status'].startswith(
                ('NETEISINGA', 'NUORODA PAKEISTA')
        ):
            continue

        y = int(r['year'])
        l = r['league']
        url = r['source_url']
        p = ROOT / r['file']

        token = (p, y, l, r['stage'], r['type'])

        if token in seen:
            continue

        seen.add(token)

        try:
            if r['type'] == 'annual':
                count = import_annual(p, r, y, l, url)
            else:
                n = int(r['stage'])

                if (y, l, n) not in stages:
                    continue

                stage_info(r)
                count = import_stage(p, r, stage_id(y, l, n), url)

            status = 'Nuskaityta' if count else 'Reikia patikrinti'

            if r['status'] == 'PATIKRINTI ANTRAŠTĘ':
                status = 'Patikrinti antraštę'

        except Exception as e:
            count, status = 0, str(e)

        report.append([r['file'], l, r['type'], count, status])
        print(p.name, count, status, flush=True)

    if (2023, 'PRO', 2) in stages:
        stages[2023, 'PRO', 2][7] = 1

    with (ROOT / 'import_report.csv').open(
            'w', encoding='utf-8-sig', newline=''
    ) as f:

        w = csv.writer(f)
        w.writerow(['failas', 'lyga', 'tipas', 'irasai', 'busena'])
        w.writerows(report)

    stage_ids = {row[0] for row in stages.values()}
    driver_ids = {row[0] for row in drivers.values()}

    assert all(s in stage_ids and d in driver_ids for s, d in results)

    for (s, _, _), (a, b, w, _) in battles.items():
        assert (s, a) in results and (b is None or (s, b) in results)
        assert a != b and (w is None or w in (a, b))

    generate_sql()

    print('Vairuotojai:', len(drivers))
    print('Komandos:', len(teams))
    print('Etapai:', len(stages))
    print('Etapų rezultatai:', len(results))
    print('Dvikovos:', len(battles))
    print('Sezono rezultatai:', len(seasons))
    print('Data.sql sukurtas')


if __name__ == '__main__':
    main()