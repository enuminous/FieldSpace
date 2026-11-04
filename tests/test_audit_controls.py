"""Negative controls ensure CI rejects defects rather than merely reporting them."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from itertools import combinations
from scripts.audit_fieldspace import audit, HEADER
from scripts.check_simulation_results import check, SECTORS


class SourceControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = Path("EFMW_165_field_equations.txt").read_text()

    def test_exact_overlap_bins(self):
        self.assertEqual(audit(self.source)["overlap_spectrum"], {0: 4620, 1: 6930, 2: 1980})

    def test_source_mutations_rejected(self):
        starts = list(HEADER.finditer(self.source))
        first = self.source[starts[0].start():starts[1].start()]
        variants = {
            "missing": self.source[:starts[-1].start()],
            "empty": self.source[:starts[-1].end()],
            "duplicate": self.source + "\n" + first,
            "unknown sector": self.source.replace("('E', 'M', 'S')", "('Z', 'M', 'S')", 1),
            "statement removed": self.source.replace("GR (Einstein):", "Removed:", 1),
        }
        for label, text in variants.items():
            with self.subTest(label=label):
                self.assertFalse(audit(text)["passed"])

    def test_cli_exit_status(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.txt"
            for text, expected in ((self.source, 0), ("", 1)):
                path.write_text(text)
                result = subprocess.run([sys.executable, "scripts/audit_fieldspace.py", "--source", str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, expected)
                self.assertEqual(json.loads(result.stdout)["passed"], expected == 0)


class SimulationControls(unittest.TestCase):
    def test_output_mutations_rejected(self):
        cases = [("full", ""), ("term_no_pair", ""), ("term_no_triple", ""), ("term_linear_only", "")]
        for n in (1, 2, 3):
            cases += [(f"remove{n}", "".join(c)) for c in combinations(SECTORS, n)]
        rows = [dict(kind=k, removed=r, stable="1", final_norm="0.1", peak="0.2", mean_tail="0.1", delta_mean_tail="0", max_abs_final="0.1") for k, r in cases]
        summary = dict(run_count=235, all_stable=True, status="toy structural simulation only; not physical validation")
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            def write(rs, sm):
                (directory / "simulation_summary.json").write_text(json.dumps(sm))
                with (directory / "ablation_results.csv").open("w", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(rs)
            write(rows, summary)
            self.assertEqual(check(directory), 235)
            variants = [
                (rows[:-1], summary),
                (rows[:-1] + [rows[0]], summary),
                ([dict(rows[0], stable="0")] + rows[1:], summary),
                ([dict(rows[0], final_norm="nan")] + rows[1:], summary),
                (rows, dict(summary, all_stable=False)),
                (rows, dict(summary, status="validated physics")),
            ]
            for rs, sm in variants:
                write(rs, sm)
                with self.assertRaises(ValueError): check(directory)
