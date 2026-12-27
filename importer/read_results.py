import re
import csv
import unicodedata
from decimal import Decimal, InvalidOperation

import fitz
from openpyxl import load_workbook


def clean(value):
    return ' '.join(str(value).split()) if value is not None else ''


def key(value):
    return ''.join(
        c for c in unicodedata.normalize('NFKD', clean(value).lower())
        if not unicodedata.combining(c)
    )


def number(value):
    try:
        n = Decimal(clean(value).replace(' ', '').replace(',', '.'))
        return n if n.is_finite() else None
    except InvalidOperation:
        return None


def integer(value):
    n = number(value)
    return int(n) if n is not None and n == int(n) else None


def name(value):
    s = clean(value)

    if len(s.split()) < 2 or not all(c.isalpha() or c in " -.'’" for c in s):
        return None

    if key(s) in (
            'vardas pavarde',
            'name surname',
            'bye run',
            'individuali licencija'
    ):
        return None

    if len(s.split()[0].rstrip('.')) == 1:
        return None

    return s


def csv_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


# Excel ir PDF lentelių nuskaitymas
def tables(path, source):
    if path.suffix == '.xlsx':
        book = load_workbook(path, data_only=True)

        for sheet in book:
            title = key(sheet.title)

            if source['type'] == 'annual' and title != key(source['league']):
                continue

            if '2022_SEMI-PRO_STREET_2' in path.name:
                wanted = 'semi 2 etapas' if source['league'] == 'SEMI-PRO' else '2 etapas'

                if title != wanted:
                    continue

            if source['league'] == 'SEMI-PRO' and title.startswith('street'):
                continue

            if source['league'] == 'PRO' and source['year'] == '2021' and source['stage'] == '6':
                continue

            yield sheet.title, list(sheet.values)

        book.close()

    elif path.suffix == '.pdf':
        with fitz.open(path) as document:
            for page in document:
                for table in page.find_tables().tables:
                    yield '', table.extract()


def column(headers, pattern):
    return next(
        (i for i, h in enumerate(headers) if re.fullmatch(pattern, h)),
        None
    )


def cell(row, index):
    return row[index] if index is not None and index < len(row) else None


def driver_column(headers):
    return column(
        headers,
        r'vairuotojas|driver|name|name surname|vardas,? pavarde|vardas'
    )


def driver_name(row, headers):
    i = driver_column(headers)
    s = clean(cell(row, i))

    if i is not None and headers[i] == 'vardas':
        s += ' ' + clean(cell(row, column(headers, 'pavarde')))

    return name(s)


# Sujungto vietos ir vairuotojo stulpelio atskyrimas
def align_driver_row(row, headers):
    i = driver_column(headers)

    if i is None or i == 0:
        return row

    if headers[i - 1] not in ('vieta', 'place', 'pos.', 'pos'):
        return row

    m = re.fullmatch(
        r'(\d+)\.?\s+(.+)',
        clean(cell(row, i - 1))
    )

    if m and name(m[2]):
        row = list(row)

        if len(row) == len(headers) and not clean(cell(row, i)):
            row[i - 1:i + 1] = [m[1], m[2]]

        elif len(row) == len(headers) - 1:
            row[i - 1:i] = [m[1], m[2]]

    return row


# Metinės įskaitos lentelių nuskaitymas
def annual_rows(rows):
    romans = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii']
    headers = None

    for row in rows:
        h = [key(v) for v in row]
        total = column(h, r'iskaitiniai taskai')

        if total is None:
            total = column(h, r'sezono taskai.*|viso|metine')

        if driver_column(h) is not None and total is not None:
            headers = h
            continue

        if headers is None:
            continue

        row = align_driver_row(row, headers)
        driver = driver_name(row, headers)

        total = column(headers, r'iskaitiniai taskai')

        if total is None:
            total = column(headers, r'sezono taskai.*|viso|metine')

        points = number(cell(row, total))

        if not driver:
            continue

        stages = {}

        for i, h in enumerate(headers):
            m = re.match(r'r(\d+)\b|([iv]+) etapo', h)

            if m:
                stage = int(m[1]) if m[1] else romans.index(m[2]) + 1
                score = number(cell(row, i))

                if score is not None:
                    stages[stage] = (None, score)

        if points is None and not stages:
            continue

        yield (
            driver,
            clean(cell(row, column(headers, 'komanda'))),
            integer(cell(row, column(headers, 'vieta'))),
            points,
            stages
        )


# Etapų ir kvalifikacijos lentelių nuskaitymas
def stage_rows(rows):
    fields = {
        'team': r'komanda|team',
        'start_number': r'start\.?\s*(?:o\s*)?nr\.?|start nr\.?|car\s*(?:no|nr)\.?|#',
        'qualification_run1': r'first(?: run)?|q1|r1|1 kval\. vaziavimas',
        'qualification_run2': r'second(?: run)?|q2|r2|2 kval\. vaziavimas',
        'published_best_score': r'best(?: q)?|run\.|kvalifikacijos rezultatai|kval\. rez\.|geriausia\s*s? kv\.\s*rezultata\s*s?',
        'qualification_position': r'vieta kval\.?|vieta kvali?f?i?\s*kacijo(?:je)?|vieta kvalifk?i?cijoje|vieta kvalifkiacijoje|vieta kvalifikacijoj\s*e',
        'qualification_points': r'kvalifikacijos balai|kval\. balai|kval\. taskai',
        'battle_position': r'vieta top\s*\d+|vieta 16',
        'published_stage_points': r'bendra|(?:[iv]+|\d+) etapo taskai',
        'stage_position': r'galutine\s*vieta(?: etape)?|galuti\s*n[eė] vieta'
    }

    headers = None

    for row in rows:
        h = [key(v) for v in row]

        indexes = {
            field: column(h, pattern)
            for field, pattern in fields.items()
        }

        if driver_column(h) is not None and any(
                indexes[f] is not None
                for f in fields
                if f not in ('team', 'start_number')
        ):
            headers, cols = h, indexes

            overall = any(
                cols[f] is not None
                for f in (
                    'published_stage_points',
                    'stage_position',
                    'battle_position',
                    'qualification_points'
                )
            )

            rank = column(h, r'vieta|place|pos\.?|n\.p\.k\.')
            car = column(h, r'car\s*(?:no|nr)\.?')

            if car is not None:
                cols['start_number'] = car

                if rank is None:
                    rank = column(h, '#')

            if overall and cols['stage_position'] is None:
                cols['stage_position'] = rank

            if not overall and cols['qualification_position'] is None:
                cols['qualification_position'] = rank

            if overall and cols['published_stage_points'] is not None:
                cols['battle_points'] = column(h, 'etapo taskai')

            continue

        if headers is None:
            continue

        row = align_driver_row(row, headers)
        driver = driver_name(row, headers)

        if not driver:
            continue

        data = {}

        for field, i in cols.items():
            value = cell(row, i)

            if field == 'team':
                data[field] = clean(value)

            elif field == 'start_number':
                data[field] = clean(value).lstrip('#') or None

            elif field == 'battle_position':
                m = re.fullmatch(
                    r'(\d+)(?:\s*[-–]\s*(\d+))?\.?',
                    clean(value)
                )

                if m:
                    data['battle_position_from'] = int(m[1])
                    data['battle_position_to'] = int(m[2] or m[1])

            elif field.endswith('position'):
                data[field] = integer(value)

            else:
                data[field] = number(value)

        if any(
                v is not None and v != ''
                for k, v in data.items()
                if k not in ('team', 'start_number')
        ):
            yield driver, data