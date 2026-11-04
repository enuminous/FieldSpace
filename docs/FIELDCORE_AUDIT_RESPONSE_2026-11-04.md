# FieldCore audit follow-up — 2026-11-04

Source: [FieldCore extraction audit](https://github.com/the-far-queen/fieldcore/blob/main/docs/fieldspace-extraction-2026-10-06.md), reviewing historical FieldSpace commit `3a5b659`.

## Already corrected before this follow-up

At baseline `58971dc06f5f66ab5a23cdebb8aaf3a3006e7a99`, the stale 164-block assertion had been replaced by the complete 165-block test. CI already triggered on every push, pull request, and manual dispatch. The Lean proofs had also moved from native decision procedures to kernel evaluation. The external audit's old observations must not be described as current defects.

## Remaining reliability gaps addressed

- The source audit previously printed findings but returned success even for a damaged source. It now fails on missing, duplicate, unexpected or empty blocks, wrong statement inventory, wrong sector incidence, and wrong pairwise overlap counts.
- The exact overlap bins are enumerated over source triplets: 4,620 disjoint pairs, 6,930 with one shared sector, and 1,980 with two. This is a Python source check; it does not claim a new Lean theorem.
- Negative controls mutate the source and check CLI failure, protecting against a regression to report-only auditing.
- The simulation job previously checked only 235 CSV rows. It now checks exact ablation-case coverage, uniqueness, finite output statistics, synthetic stability flags, and the evidence-boundary label. Mutation tests cover missing/duplicate cases, nonfinite data and false stability/validation labels.
- CI saves source audit and simulation outputs as an artifact and records the tested commit in its summary.

## Preserved boundaries

The frozen equations and Lean dependency pins are unchanged. The simulator remains explicitly synthetic, not a solution of the proposed field equations or a generic harness promising physical dynamics. This change does not import FieldCore code, select license terms, or close the unresolved physical units, currents, conservation and empirical-validation obligations.

Local verification: seven unittest methods passed (including mutation subcases), complete structural audit passed, and all 235 synthetic cases passed output validation. The resulting GitHub Actions run is the authority for Lean build/axiom-check outcome; local Python checks do not substitute for that run.
