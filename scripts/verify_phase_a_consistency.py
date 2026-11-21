import re
import os
import glob
import pandas as pd
from PIL import Image

def audit_archive():
    archive_path = "archive/pre_final_verification"
    all_glob = glob.glob(f"{archive_path}/**/*", recursive=True)
    files_walk = [os.path.join(r, f) for r, d, fs in os.walk(archive_path) for f in fs]
    dirs_walk = [os.path.join(r, d) for r, d, fs in os.walk(archive_path) for d in dirs]
    return {
        "glob_total": len(all_glob),
        "files_walk": len(files_walk),
        "dirs_walk": len(dirs_walk),
        "sum_walk": len(files_walk) + len(dirs_walk)
    }

def audit_ieee_figures():
    ieee_figs = [
        ("Fig 1 (Demand Actual vs Pred)", "results/figures/fig_demand_final_actual_vs_predicted.png"),
        ("Fig 2 (Surplus Scenarios Comparison)", "results/figures/fig_surplus_final_comparison.png"),
        ("Fig 3 (Perishability Kinetic Decay Curves)", "results/figures/fig_perishability_final_decay_curves.png"),
        ("Fig 4 (Perishability Category Transfer LOCO)", "results/figures/fig_perishability_final_category_evaluation.png"),
        ("Fig 5 (Perishability Thermal OOD Heatwave)", "results/figures/fig_perishability_final_ood_evaluation.png")
    ]
    res = []
    for label, path in ieee_figs:
        if not os.path.exists(path):
            res.append((label, path, "MISSING", None, None, None))
            continue
        try:
            img = Image.open(path)
            dpi = img.info.get("dpi", (None, None))
            w_px, h_px = img.size
            dpi_val = dpi[0] if dpi[0] is not None else 300.0
            w_in = w_px / dpi_val
            h_in = h_px / dpi_val
            res.append((label, path, "OK", img.size, dpi, (w_in, h_in)))
        except Exception as e:
            res.append((label, path, f"ERROR: {e}", None, None, None))
    return res

def scan_text_claims(doc_path):
    if not os.path.exists(doc_path):
        return f"File not found: {doc_path}"
    with open(doc_path, "r", encoding="utf-8") as f:
        text = f.read()

    findings = {}
    # Check 0.9990 framing
    matches_9990 = list(re.finditer(r"0\.9990", text))
    findings["0.9990_count"] = len(matches_9990)
    findings["0.9990_snippets"] = [
        text[max(0, m.start() - 100):min(len(text), m.end() + 100)].replace("\n", " ")
        for m in matches_9990
    ]

    # Check 0.0966 framing
    matches_0966 = list(re.finditer(r"0\.0966", text))
    findings["0.0966_count"] = len(matches_0966)
    findings["0.0966_snippets"] = [
        text[max(0, m.start() - 100):min(len(text), m.end() + 100)].replace("\n", " ")
        for m in matches_0966
    ]

    # Check distinction keywords
    findings["synthetic_or_simulated_count"] = len(list(re.finditer(r"synthetic|simulation|benchmark", text, re.I)))
    findings["real_world_count"] = len(list(re.finditer(r"real-world", text, re.I)))
    return findings

def audit_manifest():
    manifest_path = "results/csv/artifact_manifest.csv"
    if not os.path.exists(manifest_path):
        return "Manifest missing"
    df = pd.read_csv(manifest_path)
    # Check 16 figures
    figs = df[df["artifact_filename"].str.endswith(".png")]
    # Check actual figures on disk
    active_figs = glob.glob("results/figures/*.png")
    return {
        "manifest_total_rows": len(df),
        "manifest_figures": len(figs),
        "disk_figures": len(active_figs),
        "manifest_types": df["artifact_type"].value_counts().to_dict(),
        "archived_rows": df[df["status"] == "Archived"]["artifact_filename"].tolist()
    }

if __name__ == "__main__":
    print("=== ARCHIVE AUDIT ===")
    dirs = [] # placeholder
    arch = audit_archive()
    for k, v in arch.items():
        print(f"  {k}: {v}")

    print("\n=== IEEE FIGURES ===")
    figs = audit_ieee_figures()
    for f in figs:
        print(f"  {f[0]}: {f[2]} | Path: {f[1]} | Size: {f[3]} | DPI: {f[4]} | Inches: {f[5]}")

    print("\n=== MANIFEST AUDIT ===")
    man = audit_manifest()
    for k, v in man.items():
        print(f"  {k}: {v}")

    print("\n=== TEXT CLAIMS SCAN ===")
    docs_to_scan = [
        "docs/experiment_report.md",
        "docs/model_methodology.md",
        "docs/publication_figure_selection.md",
        "docs/final_ml_verification_report.md"
    ]
    for d in docs_to_scan:
        print(f"\n--- {d} ---")
        f = scan_text_claims(d)
        print(f"  R2=0.9990 occurrences: {f.get('0.9990_count', 0)}")
        for snip in f.get('0.9990_snippets', [])[:2]:
            print(f"    Snippet: {snip[:160]}...")
        print(f"  R2=0.0966 occurrences: {f.get('0.0966_count', 0)}")
        for snip in f.get('0.0966_snippets', [])[:2]:
            print(f"    Snippet: {snip[:160]}...")

