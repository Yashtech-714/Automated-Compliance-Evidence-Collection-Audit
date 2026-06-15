"""
src/engine/gap_engine.py
------------------------
Gap analysis engine.

Categories:
  - missing_evidence   : requirement has no mapped evidence
  - stale_evidence     : evidence age > STALE_AFTER_DAYS
  - low_confidence     : cosine similarity < LOW_CONFIDENCE_THRESHOLD
  - rejected_evidence  : verification_status in (rejected, gap, needs_update)
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd


STALE_AFTER_DAYS = 30
LOW_CONFIDENCE_THRESHOLD = 0.60
TODAY = datetime.now(timezone.utc).replace(tzinfo=None)

REJECTED_STATUSES = {"rejected", "gap", "needs_update", "non compliant"}


def _age_days(date_str: Any) -> Optional[float]:
    try:
        ts = pd.to_datetime(date_str, errors="coerce")
        if pd.isna(ts):
            return None
        ts_naive = ts.tz_convert(None) if getattr(ts, "tzinfo", None) else ts
        return (TODAY - ts_naive).days
    except Exception:
        return None


def identify_gaps(
    requirements_df: pd.DataFrame,
    links_df: pd.DataFrame,
    evidence_df: pd.DataFrame,
) -> List[Dict]:
    """
    Identify all compliance gaps across four categories.

    Returns list of gap dicts with keys:
        category, title, requirementId, evidenceId (optional), severity, recommendation
    """
    # Build lookup tables
    ev_lookup: Dict[str, Dict] = {}
    for _, row in evidence_df.iterrows():
        eid = str(row.get("evidence_id", "")).strip()
        ev_lookup[eid] = row.to_dict()

    # Group links by requirement
    links_grouped: Dict[str, List] = {}
    for _, row in links_df.iterrows():
        rid = str(row.get("requirement_id", "")).strip()
        links_grouped.setdefault(rid, []).append(row)

    gaps: List[Dict] = []

    for _, req_row in requirements_df.iterrows():
        rid = str(req_row.get("requirement_id", "")).strip()
        policy = str(req_row.get("policy_name", "")).strip()
        req_text = str(req_row.get("requirement_text", "")).strip()

        linked = links_grouped.get(rid, [])
        if not linked:
            gaps.append({
                "category": "missing_evidence",
                "title": "Missing evidence",
                "requirementId": rid,
                "evidenceId": None,
                "policyName": policy,
                "requirementText": req_text,
                "severity": "Critical",
                "recommendation": "No evidence is mapped to this requirement. Attach validated evidence or remediate the control gap immediately.",
            })
            continue

        for link in linked:
            eid = str(link.get("evidence_id", "")).strip()
            sim = float(link.get("similarity", 0) or 0)
            ev = ev_lookup.get(eid, {})
            status_raw = str(ev.get("status", ev.get("verification_status", ""))).strip().lower()
            date_str = ev.get("collection_date") or ev.get("review_date")
            age = _age_days(date_str)
            conf = float(ev.get("confidence_score") or 0)

            if status_raw in REJECTED_STATUSES:
                gaps.append({
                    "category": "rejected_evidence",
                    "title": "Rejected evidence",
                    "requirementId": rid,
                    "evidenceId": eid,
                    "policyName": policy,
                    "requirementText": req_text,
                    "severity": "Low",
                    "recommendation": "Replace rejected artifacts with approved control evidence.",
                })
            elif age is not None and age > STALE_AFTER_DAYS:
                gaps.append({
                    "category": "stale_evidence",
                    "title": "Stale evidence",
                    "requirementId": rid,
                    "evidenceId": eid,
                    "policyName": policy,
                    "requirementText": req_text,
                    "severity": "High",
                    "recommendation": f"Evidence is {int(age)} days old (threshold: {STALE_AFTER_DAYS}). Refresh and re-verify.",
                })
            elif conf < LOW_CONFIDENCE_THRESHOLD or sim < LOW_CONFIDENCE_THRESHOLD:
                gaps.append({
                    "category": "low_confidence",
                    "title": "Low confidence evidence",
                    "requirementId": rid,
                    "evidenceId": eid,
                    "policyName": policy,
                    "requirementText": req_text,
                    "severity": "Medium",
                    "recommendation": "Collect stronger evidence with a clearer audit trail to improve confidence score.",
                })

    return gaps


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    req_df = pd.read_csv(root / "requirements.csv")
    ev_df = pd.read_csv(root / "sample_data" / "evidence_artifacts.csv")
    links_path = root / "requirement_evidence_links.csv"
    links_df = pd.read_csv(links_path) if links_path.exists() else pd.DataFrame(columns=["requirement_id", "evidence_id", "similarity"])

    gaps = identify_gaps(req_df, links_df, ev_df)
    print(f"✓ Found {len(gaps)} gaps")
    by_cat: Dict[str, int] = {}
    for g in gaps:
        by_cat[g["category"]] = by_cat.get(g["category"], 0) + 1
    for cat, count in by_cat.items():
        print(f"  {cat}: {count}")


if __name__ == "__main__":
    main()
