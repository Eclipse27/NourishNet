"""
Run scripts/final_numerical_consistency_audit.py WITHOUT touching results/, and check
that it reproduces the committed audit outputs.

The audit script writes two CSVs into results/phase_d/final_audit/. This wrapper
redirects those writes to a temporary directory (by patching DataFrame.to_csv for
that call only), then compares:
  * Proposed (PAPS 2.0 + PA-VRP) rows: must match the committed CSV exactly
    (numeric tolerance 0.011) -> exit code 1 if not.
  * Mass conservation and shift-compliance lines in the audit output must PASS.
  * Baseline rows: differences are reported as warnings. Baseline 3 (Prop + NN) is
    known not to be bit-for-bit reproducible (see docs/limitations_and_future_work.md).

Usage: python scripts/verify_audit_reproduces.py
"""

import contextlib
import io
import os
import sys
import tempfile

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
os.chdir(ROOT)

TARGETS = {
    "results/phase_d/final_audit/numerical_consistency_audit_matrix.csv": "matrix.csv",
    "results/phase_d/final_audit/reconciled_benchmark_summary.csv": "summary.csv",
}


def main() -> int:
    tmp = tempfile.mkdtemp(prefix="nn_audit_")
    orig = pd.DataFrame.to_csv

    def redirected(self, path_or_buf=None, *a, **k):
        if isinstance(path_or_buf, str) and path_or_buf in TARGETS:
            path_or_buf = os.path.join(tmp, TARGETS[path_or_buf])
        elif isinstance(path_or_buf, str) and path_or_buf.startswith("results/"):
            raise RuntimeError(f"audit tried to write {path_or_buf}; refusing")
        return orig(self, path_or_buf, *a, **k)

    import final_numerical_consistency_audit as audit
    buf = io.StringIO()
    pd.DataFrame.to_csv = redirected
    try:
        with contextlib.redirect_stdout(buf):
            audit.run_numerical_consistency_audit()
    finally:
        pd.DataFrame.to_csv = orig
    out = buf.getvalue()
    ok = True
    if "PERFECT MASS CONSERVATION VERIFIED" not in out:
        print("FAIL: mass conservation line missing from audit output")
        ok = False
    proposed_block = out.split("Pipeline: Proposed")[1].split("Pipeline:")[0] if "Pipeline: Proposed" in out else ""
    if "Shift Feasible in All Scenarios? YES" not in proposed_block:
        print("FAIL: proposed pipeline not shift feasible in all scenarios")
        ok = False

    for committed, name in TARGETS.items():
        new = pd.read_csv(os.path.join(tmp, name))
        old = pd.read_csv(committed)
        key = ["scenario_id", "pipeline"] if "scenario_id" in old.columns else ["pipeline"]
        merged = old.merge(new, on=key, suffixes=("_committed", "_rerun"))
        num = [c for c in old.columns if c not in key and pd.api.types.is_numeric_dtype(old[c])]
        for _, row in merged.iterrows():
            diffs = [c for c in num if abs(float(row[f"{c}_committed"]) - float(row[f"{c}_rerun"])) > 0.011]
            if diffs:
                label = " / ".join(str(row[k]) for k in key)
                if str(row["pipeline"]).startswith("Proposed"):
                    print(f"FAIL {name}: {label}: {diffs}")
                    ok = False
                else:
                    print(f"warn {name}: {label}: baseline differs in {diffs}")
    print("Audit outputs written to", tmp, "(results/ untouched)")
    print("RESULT:", "PASS (proposed pipeline reproduces the committed audit)" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
