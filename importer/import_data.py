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
organizers = {}

DRIVER_NAMES = {
    'arnas kavokevicius': 'Arnas Kazokevičius',
    'deimante radzevicute': 'Deimantė Radzevičiūtė',
    'dovydas zdarovinis zvinak': 'Dovydas Zdarovinis Žvinakevičius',
    'dovydas zdaroviniszvinakevicius': 'Dovydas Zdarovinis Žvinakevičius',
    'dovydas zvinakevicius': 'Dovydas Zdarovinis Žvinakevičius',
    'edvinas saviskas': 'Edvinas Savickas',
    'elvinas jaruskevicius': 'Elvinas Jaruševičius',
    'geraldas zygimantas slapi': 'Geraldas Žygimantas Šlapikas',
    'grejus jorisbugenis': 'Grėjus Joris Bugenis',
    'grejusjoris bugenis': 'Grėjus Joris Bugenis',
    'simonas vilcinkas': 'Simonas Vilčinskas',
    'indre senkute- gedgaudiene': 'Indrė Senkutė-Gedgaudienė',
    'indre senkute gedgaudiene': 'Indrė Senkutė-Gedgaudienė',
    'ignas urbonavicius': 'Ignas Urbanovičius',
    'julius damsas': 'Julius Damašas',
    'kamila palka-bujkowska': 'Kamila Pałka-Bujkowska',
    'kestutis telementas': 'Kęstutis Telmentas',
    'kristjam salmre': 'Kristjan Salmre',
    'leonid kasputin': 'Leonid Kapustin',
    'linas klevinkas': 'Linas Klevinskas',
    'norbertas daunaravicius': 'Norbertas Daunoravičius',
    'paulius petraukas': 'Paulius Petrauskas',
    'valdas vildzegelskis': 'Valdas Vindžigelskis',
    'valdas vildzigelskis': 'Valdas Vindžigelskis',
}


# Vairuotojo vardo suvienodinimas
def driver_key(value):
    k = key(value).replace('’', "'")
    return key(DRIVER_NAMES.get(k, k))


def get_id(items, value):
    if not value or key(value) in ('-', '0', 'individuali licencija', 'individuali'):
        return None

    k = driver_key(value) if items is drivers else clean(value).casefold()

    if items is drivers:
        value = DRIVER_NAMES.get(key(value), value)

    if k not in items:
        items[k] = (len(items) + 1, clean(value))

    return items[k][0]


def stage_id(year, league, stage):
    k = (year, league, stage)

    if k not in stages:
        stages[k] = [len(stages) + 1, year, league, stage,
                     None, None, None, None, None, None]

    return stages[k][0]


def put_result(sid, driver, source, data):
    driver_id = get_id(drivers, driver)
    row = results.setdefault((sid, driver_id), {})

    previous_number = row.get('start_number')
    start_number = data.get('start_number')
    if previous_number and start_number:
        # LT7 ir LT07 žymi tą patį numerį
        pattern = r'(?<=\D)0+(?=[0-9])|^0+(?=[0-9])'
        if re.sub(pattern, '', previous_number.upper()) != re.sub(pattern, '', start_number.upper()):
            raise ValueError(f'Nesutampa to paties etapo vairuotojo {driver} starto numeriai')

    for field, value in data.items():
        if field == 'team':
            field, value = 'team_id', get_id(teams, value)

        if value is not None:
            row[field] = value

    if not row.get('source_url') or any(
            field not in ('start_number', 'bracket_seed') and value is not None
            for field, value in data.items()
    ):
        row['source_url'] = source

    return driver_id


# Metinių rezultatų importavimas
def add_annual(year, league, url, driver, team, rank, points, scores):
    did = get_id(drivers, driver)

    record = (year, league, did)
    previous = seasons.get(record)

    if previous is not None and previous[1] is not None and rank is None:
        return

    if points is not None:
        if previous is not None and not (
                rank is not None and
                (previous[1] is None or rank < previous[1])
        ):
            return
        seasons[record] = [get_id(teams, team), rank, points, url]

    for stage, (position, score) in scores.items():
        if (year, league, stage) in stages:
            sid = stage_id(year, league, stage)
            row = results.setdefault((sid, did), {})
            row['season_stage_position'] = position
            row['season_stage_points'] = score
            row['annual_source_url'] = url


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
                    int(m[2]) if m[3] else start.month,
                    int(m[3]) if m[3] else int(m[2])
                )

            if end >= start:
                row[4:6] = [start.isoformat(), end.isoformat()]

        except ValueError:
            pass

    if m and ',' in text[m.end():]:
        location = text[m.end():].split(',', 1)[1]
        row[6] = location.split(')')[0].strip(' (') or None

    if not row[8]:
        row[8] = source['source_url']


# Kalendoriaus informacijos papildymas
def add_metadata():
    for r in csv_rows(ROOT / 'stage_metadata.csv'):
        k = (int(r['year']), r['league'], int(r['stage']))
        if k not in stages:
            continue
        row = stages[k]
        row[7] = get_id(organizers, r['organizer'])
        row[9] = r['metadata_source_url']
        for i, field in [(4, 'start_date'), (5, 'end_date'), (6, 'location')]:
            if not row[i] and r[field]:
                row[i] = r[field]


# Dvikovų vietų nustatymas pagal žinomus rezultatus
def add_battle_positions():
    eliminated = {}
    ranges = {'TOP48': (33, 48), 'TOP32': (17, 32),
              'TOP16': (9, 16), 'TOP8': (5, 8)}

    for (sid, round_name, _), (a, b, winner, _) in battles.items():
        if b is None or winner not in (a, b):
            continue
        loser = b if winner == a else a
        if round_name in ranges:
            eliminated.setdefault((sid, loser), set()).add(ranges[round_name])
        elif round_name in ('FINAL', 'THIRD'):
            position = 1 if round_name == 'FINAL' else 3
            eliminated.setdefault((sid, winner), set()).add((position, position))
            eliminated.setdefault((sid, loser), set()).add((position + 1, position + 1))

    for k, positions in eliminated.items():
        if len(positions) == 1 and not results[k].get('battle_position_from'):
            first, last = next(iter(positions))
            results[k]['battle_position_from'] = first
            results[k]['battle_position_to'] = last


# Kvalifikacijos vietų nustatymas iš pilnos rezultatų lentelės
def add_qualification_positions():
    by_stage = {}
    for (sid, did), row in results.items():
        by_stage.setdefault(sid, []).append(row)
    for rows in by_stage.values():
        scored = []
        for row in rows:
            runs = [row.get('qualification_run1'), row.get('qualification_run2')]
            values = [v for v in runs if v is not None]
            best = row.get('published_best_score')
            if best is None and values:
                best = max(values)
            if best is None:
                break
            second = min(values) if len(values) == 2 else None
            scored.append((best, second, row))
        if len(scored) != len(rows):
            continue
        for best, second, row in scored:
            if row.get('qualification_position') is not None:
                continue
            tied = [(b, s) for b, s, other in scored if b == best and other is not row]
            if tied and (second is None or any(s is None or s == second for _, s in tied)):
                continue
            row['calculated_qualification_position'] = 1 + sum(
                b > best or (b == best and second is not None and s is not None and s > second)
                for b, s, _ in scored
            )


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
        'published_stage_points source_url season_stage_points season_stage_position '
        'annual_source_url calculated_qualification_position'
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
               organizers.values())

        insert(f, 'Stages',
               ['stage_id', 'season_year', 'league_code', 'stage_number',
                'start_date', 'end_date', 'location', 'organizer_id', 'source_url',
                'metadata_source_url'],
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

        f.write('ALTER TABLE Stages WITH CHECK CHECK CONSTRAINT CK_Stages_Dates;\n')
        f.write('COMMIT;\n')


def main():
    for collection in (drivers, teams, organizers, stages, results, seasons, battles, report):
        collection.clear()
    for r in csv_rows(ROOT / 'coverage.csv'):
        if 'ATŠAUKTAS' not in r['status']:
            stage_id(int(r['year']), r['league'], int(r['stage']))

    sources = csv_rows(ROOT / 'sources.csv')
    seen = set()
    errors = 0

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

            if not count:
                raise ValueError('Nerasta importuotinų rezultatų')
            status = 'Nuskaityta'

        except Exception as e:
            errors += 1
            count, status = 0, str(e)

        report.append([r['file'], l, r['type'], count, status])
        print(p.name, count, status, flush=True)

    add_metadata()
    add_battle_positions()
    add_qualification_positions()

    with (ROOT / 'import_report.csv').open(
            'w', encoding='utf-8-sig', newline=''
    ) as f:

        w = csv.writer(f)
        w.writerow(['failas', 'lyga', 'tipas', 'irasai', 'busena'])
        w.writerows(report)

    if errors:
        raise SystemExit('Importas nutrauktas. Klaidų sąrašas pateiktas import_report.csv')

    stage_ids = {row[0] for row in stages.values()}
    driver_ids = {row[0] for row in drivers.values()}

    assert all(s in stage_ids and d in driver_ids for s, d in results)

    for (s, _, _), (a, b, w, _) in battles.items():
        assert (s, a) in results and (b is None or (s, b) in results)
        assert a != b and (w is None or w in (a, b))

    generate_sql()

    print('Vairuotojai:', len(drivers))
    print('Komandos:', len(teams))
    print('Organizatoriai:', len(organizers))
    print('Etapai:', len(stages))
    print('Etapų rezultatai:', len(results))
    print('Dvikovos:', len(battles))
    print('Sezono rezultatai:', len(seasons))
    print('Data.sql sukurtas')


if __name__ == '__main__':
    main()
