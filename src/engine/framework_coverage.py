"""
src/engine/framework_coverage.py
---------------------------------
Standalone framework coverage computation.
Can be run directly or imported by the API.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List

import pandas as pd


def compute_framework_coverage(requirements_df: pd.DataFrame, links_df: pd.DataFrame) -> List[Dict]:
    """
    Compute per-framework coverage %.

    Args:
        requirements_df: must have columns requirement_id, frameworks, (status optional)
        links_df: must have columns requirement_id, evidence_id, similarity

    Returns:
        List of dicts: name, coverage, requirementsCount, compliantCount, nonCompliantCount, mappedRequirements
    """
    # Requirements that have at least one evidence link
    reqs_with_evidence = set(links_df["requirement_id"].unique())

    fw_map: Dict[str, Dict] = {}

    for _, row in requirements_df.iterrows():
        rid = str(row.get("requirement_id", "")).strip()
        fw_raw = str(row.get("frameworks", "")).strip()
        parts = [p.strip().split()[0] for p in fw_raw.split(",") if p.strip()]

        has_evidence = rid in reqs_with_evidence

        for fw in parts:
            if not fw:
                continue
            if fw not in fw_map:
                fw_map[fw] = {"total": 0, "covered": 0, "mapped": []}
            fw_map[fw]["total"] += 1
            fw_map[fw]["mapped"].append(rid)
            if has_evidence:
                fw_map[fw]["covered"] += 1

    result = []
    for name, data in fw_map.items():
        total = data["total"]
        covered = data["covered"]
        coverage = round((covered / total) * 100) if total > 0 else 0
        result.append({
            "name": name,
            "coverage": coverage,
            "requirementsCount": total,
            "compliantCount": covered,
            "nonCompliantCount": total - covered,
            "mappedRequirements": data["mapped"],
        })

    return sorted(result, key=lambda x: x["coverage"], reverse=True)


def save_framework_summary(coverage: List[Dict], output_path: Path) -> None:
    """Persist framework coverage to CSV."""
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["name", "coverage", "requirementsCount", "compliantCount", "nonCompliantCount"],
        )
        writer.writeheader()
        for fw in coverage:
            writer.writerow({
                "name": fw["name"],
                "coverage": fw["coverage"],
                "requirementsCount": fw["requirementsCount"],
                "compliantCount": fw["compliantCount"],
                "nonCompliantCount": fw["nonCompliantCount"],
            })


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    req_df = pd.read_csv(root / "requirements.csv")
    links_path = root / "requirement_evidence_links.csv"
    links_df = pd.read_csv(links_path) if links_path.exists() else pd.DataFrame(columns=["requirement_id", "evidence_id", "similarity"])

    coverage = compute_framework_coverage(req_df, links_df)
    out = root / "framework_summary.csv"
    save_framework_summary(coverage, out)

    print(f"✓ Framework coverage written to {out.name}")
    for fw in coverage:
        print(f"  {fw['name']:12s}  {fw['coverage']:3d}%  ({fw['compliantCount']}/{fw['requirementsCount']} reqs)")


if __name__ == "__main__":
    main()
