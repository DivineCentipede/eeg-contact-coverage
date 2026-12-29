#!/usr/bin/env python3
"""Phanes Sentinel study. Count missing-site patterns on a hypothetical grid.

Python 3.8+, standard library only. Run without arguments to verify the CSVs
beside this file. To generate a fresh copy use --write NEW_DIRECTORY.
"""
import argparse
import csv
from collections import Counter
from io import StringIO
from itertools import combinations
from math import comb, sqrt
from pathlib import Path

# Row-major coordinates with A1 at top left. No electrode names or scalp units.
SITES = tuple((x, y) for y in range(1, 9) for x in range(1, 9))
INNER = tuple((x, y) for x, y in SITES if 2 <= x <= 7 and 2 <= y <= 7)
CENTRES = tuple((x, y) for x, y in INNER if 3 <= x <= 6 and 3 <= y <= 6)
EXAMPLES = {
    "dispersed": ((3, 3), (5, 3), (4, 4), (3, 5), (5, 5)),
    "line": ((2, 4), (3, 4), (4, 4), (5, 4), (6, 4)),
    "cross": ((4, 3), (3, 4), (4, 4), (5, 4), (4, 5)),
}


def label(point):
    x, y = point
    return "ABCDEFGH"[x - 1] + str(y)


def d2(a, b):
    """Squared Euclidean distance in grid pitches."""
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


# Immediate neighbours share a side. Cache them once for the entire census.
NEAR = {p: frozenset(q for q in SITES if d2(p, q) == 1) for p in INNER}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def metrics(missing):
    """Return total links from missing to retained sites and worst local count."""
    counts = [len(NEAR[p] - missing) for p in missing]
    return sum(counts), min(counts)


def encode(rows):
    stream = StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue()


def census():
    grouped = Counter()
    isolated = set()
    for selection in combinations(INNER, 5):
        missing = frozenset(selection)
        links, least = metrics(missing)
        grouped[links, least] += 1
        if least == 0:
            isolated.add(missing)

    # An isolated missing site consumes the whole five-site budget. A cross
    # fits inside the removable area only for centres in C3 through F6.
    expected = {frozenset(((x, y), (x + 1, y), (x - 1, y),
                           (x, y + 1), (x, y - 1))) for x, y in CENTRES}
    check(isolated == expected and len(isolated) == 16, "Cross check failed")
    check(sum(grouped.values()) == comb(36, 5), "Pattern total differs")

    # Independently sum over edges. The inner 6 x 6 has 60 internal edges
    # and 24 links to the fixed rim. An internal edge contributes when exactly
    # one end is missing. A rim link contributes when its inner end is missing.
    link_sum = 60 * 2 * comb(34, 4) + 24 * comb(35, 4)
    check(sum(k[0] * n for k, n in grouped.items()) == link_sum,
          "Independent edge total differs")
    return grouped


def tables():
    check(len(SITES) == 64 and len(INNER) == 36 and
          all(len(NEAR[p]) == 4 for p in INNER), "Grid mismatch")
    sites = [("site", "column", "row", *EXAMPLES)]
    for p in SITES:
        sites.append((label(p), *p, *(int(p not in m) for m in EXAMPLES.values())))

    cases = [("pattern", "missing_sites", "retained", "links",
              "min_retained_neighbours", "max_nearest_distance_pitches",
              "min_retained_neighbours_with_diagonals")]
    expected = {"dispersed": (20, 4, 1), "line": (12, 2, 1), "cross": (12, 0, 2)}
    for name, points in EXAMPLES.items():
        missing = frozenset(points)
        check(len(missing) == 5 and missing <= set(INNER), "Invalid example")
        retained = set(SITES) - missing
        links, least = metrics(missing)
        worst_d2 = max(min(d2(p, q) for q in retained) for p in missing)
        # Sensitivity check. Add the four diagonal sites to each neighbourhood.
        least8 = min(sum(d2(p, q) <= 2 for q in retained) for p in missing)
        check((links, least, worst_d2) == expected[name] and least8 >= 4,
              "Unexpected result for " + name)
        cases.append((name, " ".join(map(label, points)), len(retained), links,
                      least, format(sqrt(worst_d2), ".9g"), least8))
    grouped = census()
    counts = [("links", "min_retained_neighbours", "patterns")]
    counts.extend((*key, n) for key, n in sorted(grouped.items()))
    return {"sites.csv": encode(sites), "examples.csv": encode(cases),
            "census.csv": encode(counts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", type=Path, metavar="NEW_DIRECTORY",
                        help="write the three CSVs to a new directory")
    args = parser.parse_args()
    computed = tables()
    if args.write is None:
        root = Path(__file__).resolve().parent
        for name, content in computed.items():
            check((root / name).read_text(encoding="utf-8") == content,
                  "Does not match " + name)
        print("All three CSV files match the recomputed results.")
    else:
        args.write.mkdir(parents=True, exist_ok=False)
        for name, content in computed.items():
            (args.write / name).write_bytes(content.encode("utf-8"))
        print("Wrote three CSV files to", args.write)
    print("16 of 376,992 patterns leave a missing site with no retained side neighbour.")
    print(computed["examples.csv"], end="")


if __name__ == "__main__":
    main()
