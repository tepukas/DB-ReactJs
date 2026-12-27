import re
from collections import defaultdict

from read_results import clean, key, name, integer, cell


def matches(full, shown):
    a, b = key(full), key(shown)

    if a == b:
        return True

    parts = a.split()
    short = re.sub(r'[ .]', '', b)

    return bool(
        len(parts) > 1 and
        short == parts[0][0] + ''.join(parts[1:]).replace('-', '')
    )


# Porų nuskaitymas iš TOP32 ir TOP16 lentelių
def bracket_rows(rows):
    groups = defaultdict(list)

    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            m = re.fullmatch(r'(\d+)\s*pair', clean(value), re.I)

            if m:
                groups[j].append((i, int(m[1])))

    columns = sorted(groups)

    if len(columns) not in (1, 2) or any(
            len(groups[c]) != 8 for c in columns
    ):
        return

    size = 32 if len(columns) == 2 else 16

    def get(i, j):
        return cell(rows[i], j) if 0 <= i < len(rows) and j >= 0 else None

    def pick(pair, shown):
        found = [n for n in pair if n and matches(n, shown)]
        return found[0] if len(found) == 1 else None

    standings = {}

    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            m = re.fullmatch(
                r'([1-4])(?:st|nd|rd|th)\.?',
                clean(v),
                re.I
            )

            if m and name(get(i, j + 1)):
                standings[int(m[1])] = name(get(i, j + 1))

    finals, thirds = [], []

    for side, c in enumerate(columns):
        block = []
        direction = 1 if side == 0 else -1

        for i, match in groups[c]:
            nc = (
                c if integer(get(i + 1, c - 1)) is not None
                     and name(get(i + 1, c))
                else c + 1
            )

            r2 = i + (3 if size == 32 else 2)

            raw = (get(i + 1, nc), get(r2, nc))
            a, b = map(name, raw)

            if any(
                    not name(v) and key(v) not in (
                            '', '0', 'bye', 'byerun', 'bye run', '-'
                    )
                    for v in raw
            ):
                block.append((i, None))
                continue

            if not a and not b:
                block.append((i, None))
                continue

            if not a:
                a, b = b, a

            seeds = []

            for r in (i + 1, r2):
                driver = name(get(r, nc))

                if driver:
                    seeds.append((
                        driver,
                        integer(get(r, nc - 1)),
                        clean(get(r, nc + 1))
                    ))

            wc = nc + 2 * direction if size == 32 else 4
            wr = i + (2 if size == 32 else 3)

            if size == 32:
                winner = pick((a, b), get(wr, wc))

            else:
                found = {
                            pick((a, b), get(r, wc))
                            for r in range(len(rows))
                        } - {None}

                winner = found.pop() if len(found) == 1 else None

            if not b and winner != a:
                block.append((i, None))
                continue

            yield f'TOP{size}', match, a, b, winner, seeds

            block.append((wr, winner))

        round_size = size // 2

        while len(block) > 1:
            next_block = []

            for j in range(0, len(block), 2):
                r1, a = block[j]
                r2, b = block[j + 1]

                row = (r1 + r2) // 2

                if size == 32:
                    col = wc + direction * (1 if round_size == 16 else 2)

                    if round_size == 4:
                        shown = next(
                            (
                                standings.get(n)
                                for n in (1, 2)
                                if pick((a, b), standings.get(n))
                            ),
                            None
                        )

                    else:
                        shown = get(row, col)

                else:
                    candidates = (
                        [get(r, 7) for r in range(len(rows))]
                        if round_size == 8
                        else [standings.get(n) for n in (1, 2)]
                    )

                    found = {
                                pick((a, b), v) for v in candidates
                            } - {None}

                    shown = found.pop() if len(found) == 1 else None

                winner = pick((a, b), shown) if a and b else None

                if a and b:
                    yield (
                        f'TOP{round_size}',
                        side * (len(block) // 2) + j // 2 + 1,
                        a,
                        b,
                        winner,
                        []
                    )

                if round_size == 4 and a and b and winner:
                    finals.append(winner)
                    thirds.append(b if winner == a else a)

                next_block.append((row, winner))

            block = next_block
            round_size //= 2

            if round_size < 4:
                break

    for round_name, pair, pos in [
        ('FINAL', finals, 1),
        ('THIRD', thirds, 3)
    ]:
        if len(pair) == 2:
            yield (
                round_name,
                1,
                pair[0],
                pair[1],
                pick(pair, standings.get(pos)),
                []
            )