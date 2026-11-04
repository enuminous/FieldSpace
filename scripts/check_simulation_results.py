#!/usr/bin/env python3
"""Validate synthetic harness outputs, not physical stability or EFMW validity."""
import csv
import json
import math
from itertools import combinations
from pathlib import Path
import argparse

SECTORS = "EMS FWTIRHPA".replace(" ", "")


def check(directory):
    summary = json.loads((directory / "simulation_summary.json").read_text())
    with (directory / "ablation_results.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = {("full", ""), ("term_no_pair", ""), ("term_no_triple", ""), ("term_linear_only", "")}
    for rank in (1, 2, 3):
        expected.update((f"remove{rank}", "".join(c)) for c in combinations(SECTORS, rank))
    observed = [(r["kind"], r["removed"]) for r in rows]
    if len(rows) != 235 or set(observed) != expected or len(set(observed)) != 235:
        raise ValueError("missing, duplicate or unexpected ablation cases")
    if summary["run_count"] != 235 or summary["all_stable"] is not True:
        raise ValueError("summary count or synthetic stability check failed")
    if summary["status"] != "toy structural simulation only; not physical validation":
        raise ValueError("missing evidence boundary")
    for row in rows:
        if row["stable"] != "1": raise ValueError("unstable synthetic run")
        for name in ("final_norm", "peak", "mean_tail", "delta_mean_tail", "max_abs_final"):
            if not math.isfinite(float(row[name])): raise ValueError(f"nonfinite {name}")
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(f"Verified {check(parser.parse_args().directory)} synthetic cases; not physical validation.")
