#!/usr/bin/env python3
"""Fail-closed structural audit; not a validation of the proposed physics."""
from collections import Counter
from itertools import combinations
import argparse
import json
from pathlib import Path
import re

SECTORS = ["E", "M", "S", "F", "W", "T", "I", "R", "H", "P", "A"]
HEADER = re.compile(r"^=== Triplet \('([A-Z])', '([A-Z])', '([A-Z])'\) ===$", re.M)
EXPECTED_COUNTS = {"einstein": 45, "gauge_dynamics": 90, "bianchi": 90, "scalar": 360, "total": 585}


def audit(text):
    starts = list(HEADER.finditer(text))
    triplets = [tuple(m.groups()) for m in starts]
    keys = ["".join(sorted(t)) for t in triplets]
    expected = {"".join(sorted(c)) for c in combinations(SECTORS, 3)}
    multiplicities = Counter(keys)
    empty = [keys[i] for i, m in enumerate(starts)
             if not text[m.end():starts[i + 1].start() if i + 1 < len(starts) else len(text)].strip()]
    lines = text.splitlines()
    counts = {
        "einstein": sum(x.startswith("GR (Einstein):") for x in lines),
        "gauge_dynamics": sum(x.endswith("-gauge:") for x in lines),
        "bianchi": sum("∇_[μ" in x for x in lines),
        "scalar": sum(x.startswith("Scalar ") for x in lines),
    }
    counts["total"] = sum(counts.values())
    incidence = Counter(s for t in triplets for s in t)
    overlap = Counter(len(set(a) & set(b)) for a, b in combinations(triplets, 2))
    report = {
        "triplet_headings": len(triplets), "populated_blocks": len(triplets) - len(empty),
        "missing_triplets": sorted(expected - set(keys)),
        "unexpected_triplets": sorted(set(keys) - expected),
        "duplicate_triplets": sorted(k for k, n in multiplicities.items() if n > 1),
        "empty_triplets": empty, "statement_counts": counts,
        "sector_incidence": dict(sorted(incidence.items())),
        "overlap_spectrum": dict(sorted(overlap.items())),
    }
    errors = []
    if len(triplets) != 165: errors.append("expected 165 headings")
    for field in ("missing_triplets", "unexpected_triplets", "duplicate_triplets", "empty_triplets"):
        if report[field]: errors.append(field)
    if counts != EXPECTED_COUNTS: errors.append("statement inventory mismatch")
    if dict(incidence) != dict.fromkeys(SECTORS, 45): errors.append("sector incidence mismatch")
    if dict(overlap) != {0: 4620, 1: 6930, 2: 1980}: errors.append("overlap spectrum mismatch")
    report["errors"] = errors
    report["passed"] = not errors
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("EFMW_165_field_equations.txt"))
    args = parser.parse_args()
    report = audit(args.source.read_text())
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
