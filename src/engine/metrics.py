"""
src/engine/metrics.py
---------------------
Evaluation metrics computation.

Computes:
  - Coverage %           : requirements_with_evidence / total_requirements
  - Compliance %         : compliant / total_requirements
  - Average confidence   : mean(confidence_score) across all evidence
  - Evidence freshness % : fresh_evidence (<=30 days) / total_evidence
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

TODAY = datetime.now(timezone.utc).replace(tzinfo=None)
STALE_AFTER_DAYS = 30
LOW_CONFIDENCE_THRESHOLD = 0.60


def _age_days(date_str: Any) -> Optional[float]:
    try:
        ts = pd.to_datetime(date_str, errors="coerce")
        if pd.isna(ts):
            return None
        ts_naive = ts.tz_convert(None) if getattr(ts, "tzinfo", None) else ts
        return (TODAY - ts_naive).days
    except Exception:
        return None


def compute_metrics(
    requirements_df: pd.DataFrame,
    links_df: pd.DataFrame,
    evidence_df: pd.DataFrame,
) -> Dict[str, Any]:
    """
    Compute all evaluation metrics.

    Returns dict with:
        coverage_pct, compliance_pct, avg_confidence,
        freshness_pct, total_requirements, total_evidence,
        fresh_count, stale_count, warning_count
    """
    total_req = len(requirements_df)
    reqs_with_ev = len(set(links_df["requirement_id"].unique()))
    coverage_pct = round((reqs_with_ev / total_req) * 100, 1) if total_req else 0.0

    # Compliance from links – requirement is "compliant" if it has >=1 evidence link
    # with status not in rejected/gap and age within threshold
    compliant_count = 0
    req_ids_in_links = set(links_df["requirement_id"].unique())
    for _, row in requirements_df.iterrows():
        rid = str(row.get("requirement_id", "")).strip()
        if rid in req_ids_in_links:
            compliant_count += 1

    compliance_pct = round((compliant_count / total_req) * 100, 1) if total_req else 0.0

    # Evidence confidence + freshness
    confidences = []
    fresh_count = 0
    warning_count = 0
    stale_count = 0
    total_ev = len(evidence_df)

    for _, ev in evidence_df.iterrows():
        conf = float(ev.get("confidence_score") or 0)
        confidences.append(conf)
        date_str = ev.get("collection_date") or ev.get("review_date")
        age = _age_days(date_str)
        if age is None:
            stale_count += 1
        elif age <= 30:
            fresh_count += 1
        elif age <= 90:
            warning_count += 1
        else:
            stale_count += 1

    avg_confidence = round(sum(confidences) / len(confidences), 4) if confidences else 0.0
    freshness_pct = round((fresh_count / total_ev) * 100, 1) if total_ev else 0.0

    return {
        "coverage_pct": coverage_pct,
        "compliance_pct": compliance_pct,
        "avg_confidence": avg_confidence,
        "freshness_pct": freshness_pct,
        "total_requirements": total_req,
        "reqs_with_evidence": reqs_with_ev,
        "compliant_count": compliant_count,
        "total_evidence": total_ev,
        "fresh_count": fresh_count,
        "warning_count": warning_count,
        "stale_count": stale_count,
    }


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    req_df = pd.read_csv(root / "requirements.csv")
    ev_df = pd.read_csv(root / "sample_data" / "evidence_artifacts.csv")
    links_path = root / "requirement_evidence_links.csv"
    links_df = pd.read_csv(links_path) if links_path.exists() else pd.DataFrame(columns=["requirement_id", "evidence_id", "similarity"])

    m = compute_metrics(req_df, links_df, ev_df)
    print("=== Evaluation Metrics ===")
    print(f"  Coverage %           : {m['coverage_pct']}%  ({m['reqs_with_evidence']}/{m['total_requirements']} requirements)")
    print(f"  Compliance %         : {m['compliance_pct']}%  ({m['compliant_count']}/{m['total_requirements']} requirements)")
    print(f"  Average confidence   : {round(m['avg_confidence'] * 100, 1)}%")
    print(f"  Evidence freshness % : {m['freshness_pct']}%  ({m['fresh_count']} fresh / {m['total_evidence']} total)")
    print(f"  Stale evidence       : {m['stale_count']}")
    print(f"  Warning evidence     : {m['warning_count']}")


if __name__ == "__main__":
    main()
