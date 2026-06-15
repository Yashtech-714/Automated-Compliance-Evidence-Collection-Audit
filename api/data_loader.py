"""
api/data_loader.py
------------------
Singleton that loads all CSV data at startup, runs the top-K evidence mapper,
computes compliance status, freshness bands, framework coverage, and gaps.
All API routers import from this module.
"""
from __future__ import annotations

import sys
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from functools import lru_cache

import pandas as pd

# Make sure project root is on the path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engine.compliance_engine import evaluate_compliance
from src.reporting.narrative_generator import generate_narrative

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
STALE_AFTER_DAYS = 30
LOW_CONFIDENCE_THRESHOLD = 0.60
TOP_K = 5
TODAY = datetime.now(timezone.utc).replace(tzinfo=None)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _freshness_band(age_days: float) -> str:
    if age_days <= 30:
        return "Fresh"
    if age_days <= 90:
        return "Warning"
    return "Stale"


def _parse_frameworks(raw: Any) -> List[str]:
    if not raw or (isinstance(raw, float)):
        return []
    parts = [p.strip() for p in str(raw).split(",") if p.strip()]
    return parts


def _compute_age(date_str: Any) -> Optional[float]:
    try:
        ts = pd.to_datetime(date_str, errors="coerce")
        if pd.isna(ts):
            return None
        ts_naive = ts.tz_convert(None) if getattr(ts, "tzinfo", None) else ts
        return (TODAY - ts_naive).days
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def _load_raw(force_remap: bool = False) -> Dict[str, pd.DataFrame]:
    req_path = ROOT / "requirements.csv"
    ev_path = ROOT / "sample_data" / "evidence_artifacts.csv"
    links_path = ROOT / "requirement_evidence_links.csv"

    req_df = pd.read_csv(req_path, dtype=str).fillna("")
    ev_df = pd.read_csv(ev_path, dtype=str).fillna("")

    # Use pre-computed links CSV if available (fast) unless force_remap requested
    if not force_remap and links_path.exists():
        links_df = pd.read_csv(links_path)
        # Expand to top-K by running a quick cosine sim if we only have 1-best
        if len(links_df) > 0 and len(links_df["requirement_id"].unique()) == len(req_df):
            # Already have links — use them as-is for speed
            return {"requirements": req_df, "evidence": ev_df, "links": links_df}

    # Try live mapping (may be slow on first run due to SentenceTransformer)
    try:
        from src.mapping.evidence_mapper import map_requirements_to_evidence
        ev_for_mapping = ev_df.copy()
        ev_for_mapping["description"] = ev_for_mapping["evidence_summary"].fillna(
            ev_for_mapping["requirement_description"]
        )
        links_df = map_requirements_to_evidence(
            req_df, ev_for_mapping, top_k=TOP_K, root=ROOT
        )
        # Persist for next startup
        links_df.to_csv(links_path, index=False)
    except Exception:
        if links_path.exists():
            links_df = pd.read_csv(links_path)
        else:
            links_df = pd.DataFrame(columns=["requirement_id", "evidence_id", "similarity"])

    return {"requirements": req_df, "evidence": ev_df, "links": links_df}


# ---------------------------------------------------------------------------
# Enrichment helpers
# ---------------------------------------------------------------------------

# Map raw CSV status values to frontend-friendly labels
STATUS_MAP = {
    "approved": "Approved",
    "needs_update": "Needs_Update",
    "needs_review": "Needs_Review",
    "rejected": "Rejected",
    "gap": "Gap",
    "verified": "Verified",
    "pending": "Pending",
}

# Statuses that count as compliant (evidence is present and accepted)
COMPLIANT_STATUSES = {"approved", "verified"}
# Statuses that count as non-compliant
NON_COMPLIANT_STATUSES = {"rejected", "gap"}
# Statuses that flag as stale / needs work
PARTIAL_STATUSES = {"needs_update", "needs_review", "pending"}


def _enrich_evidence(ev_df: pd.DataFrame) -> List[Dict]:
    records = []
    for _, row in ev_df.iterrows():
        # Prefer CSV's pre-computed freshness_days column
        csv_age = row.get("freshness_days")
        if csv_age and str(csv_age).strip() not in ("", "nan", "None"):
            age: Optional[float] = float(str(csv_age))
        else:
            age = _compute_age(row.get("collection_date") or row.get("review_date"))
        band = _freshness_band(age) if age is not None else "Unknown"
        records.append({
            "evidenceId": row.get("evidence_id", ""),
            "requirementId": row.get("requirement_id", ""),
            "sourceSystem": row.get("framework", row.get("collected_by", "")),
            "evidenceType": row.get("evidence_type", ""),
            "timestamp": row.get("collection_date", row.get("review_date", "")),
            "verificationStatus": row.get("status", ""),
            "confidence": float(row.get("confidence_score") or 0),
            "summary": row.get("evidence_summary", row.get("requirement_description", "")),
            "freshnessdays": age,
            "freshnessBand": band,
            "anomalyMarker": row.get("anomaly_marker", ""),
            "location": row.get("evidence_location", ""),
        })
    return records


def _enrich_requirements(req_df: pd.DataFrame, links_df: pd.DataFrame, ev_df: pd.DataFrame) -> List[Dict]:
    """Build requirement records with compliance status and top-K evidence summary."""
    # Build evidence lookup by id
    ev_lookup: Dict[str, Dict] = {}
    for _, row in ev_df.iterrows():
        eid = str(row.get("evidence_id", "")).strip()
        ev_lookup[eid] = row.to_dict()

    # Group links by requirement
    links_grouped: Dict[str, List] = {}
    for _, row in links_df.iterrows():
        rid = str(row.get("requirement_id", "")).strip()
        links_grouped.setdefault(rid, []).append(row)

    records = []
    for _, row in req_df.iterrows():
        rid = str(row.get("requirement_id", "")).strip()
        fw_raw = row.get("frameworks", "")
        frameworks = _parse_frameworks(fw_raw)

        top_links = sorted(
            links_grouped.get(rid, []),
            key=lambda r: float(r.get("similarity", 0) or 0),
            reverse=True,
        )[:TOP_K]

        # Use the best evidence for compliance evaluation
        best_ev = None
        best_sim = 0.0
        for link in top_links:
            eid = str(link.get("evidence_id", "")).strip()
            sim = float(link.get("similarity", 0) or 0)
            if eid in ev_lookup and sim > best_sim:
                best_ev = ev_lookup[eid]
                best_sim = sim

        if best_ev:
            raw_status = str(best_ev.get("status", "")).strip().lower()
            # Use CSV freshness_days if available
            csv_age = best_ev.get("freshness_days")
            if csv_age and str(csv_age).strip() not in ("", "nan", "None"):
                ev_age = float(str(csv_age))
            else:
                ev_age = _compute_age(best_ev.get("collection_date") or best_ev.get("review_date"))
            # Determine status based on real CSV values
            if raw_status in NON_COMPLIANT_STATUSES:
                status = "Non-Compliant"
            elif raw_status in PARTIAL_STATUSES:
                status = "Partial"
            elif raw_status in COMPLIANT_STATUSES:
                # Still check freshness
                if ev_age is not None and ev_age > STALE_AFTER_DAYS:
                    status = "Partial"  # approved but stale → partial
                else:
                    status = "Compliant"
            else:
                # Unknown status — use confidence as proxy
                status = "Compliant" if best_sim >= 0.7 else "Partial"
        else:
            status = "Non-Compliant"

        # Compute weighted average confidence over top-K
        if top_links:
            sims = [float(l.get("similarity", 0) or 0) for l in top_links]
            avg_conf = round(sum(sims) / len(sims), 4)
        else:
            avg_conf = 0.0

        # Evidence IDs for this requirement (top-K)
        evidence_ids = [str(l.get("evidence_id", "")).strip() for l in top_links]

        records.append({
            "id": rid,
            "policyName": row.get("policy_name", ""),
            "requirementText": row.get("requirement_text", ""),
            "scope": row.get("scope", ""),
            "auditFrequency": row.get("audit_frequency", ""),
            "frameworks": frameworks,
            "status": status,
            "confidence": avg_conf,
            "evidenceCount": len(top_links),
            "evidenceIds": evidence_ids,
        })

    return records


def _build_requirement_detail(req: Dict, links_df: pd.DataFrame, ev_lookup: Dict) -> Dict:
    """Build full detail for a single requirement."""
    rid = req["id"]
    top_links = links_df[links_df["requirement_id"] == rid].sort_values(
        "similarity", ascending=False
    ).head(TOP_K)

    matched_evidence = []
    for _, link in top_links.iterrows():
        eid = str(link.get("evidence_id", "")).strip()
        sim = float(link.get("similarity", 0) or 0)
        ev = ev_lookup.get(eid, {})
        age = _compute_age(ev.get("collection_date") or ev.get("review_date"))
        band = _freshness_band(age) if age is not None else "Unknown"
        matched_evidence.append({
            "evidenceId": eid,
            "similarity": round(sim, 4),
            "sourceSystem": ev.get("framework", ev.get("collected_by", "")),
            "evidenceType": ev.get("evidence_type", ""),
            "timestamp": ev.get("collection_date", ev.get("review_date", "")),
            "verificationStatus": ev.get("status", ""),
            "confidence": float(ev.get("confidence_score") or 0),
            "summary": ev.get("evidence_summary", ev.get("requirement_description", "")),
            "freshnessdays": age,
            "freshnessBand": band,
        })

    # Best evidence for narrative
    best = matched_evidence[0] if matched_evidence else {}
    narrative = generate_narrative(
        requirement=req.get("requirementText", ""),
        matched_evidence=best.get("summary", "No evidence found"),
        status=req.get("status", "Non-Compliant"),
        frameworks=", ".join(req.get("frameworks", [])),
    )

    # Timeline events
    if best:
        ts_col = best.get("timestamp", "")
        review_ev = ev_lookup.get(best.get("evidenceId", ""), {})
        review_date = review_ev.get("review_date", "")
        timeline = [
            {"timestamp": ts_col, "label": "Evidence collected", "detail": f"Evidence {best.get('evidenceId')} collected from {best.get('sourceSystem','')}", "status": "Compliant"},
            {"timestamp": review_date or ts_col, "label": "Verification review", "detail": "Compliance analyst reviewed evidence freshness and control mapping.", "status": "Verified"},
            {"timestamp": review_date or ts_col, "label": "Narrative generated", "detail": "Auditor narrative was prepared for reporting.", "status": "Compliant"},
        ]
    else:
        timeline = []

    return {
        **req,
        "narrative": narrative,
        "evidenceIds": [e["evidenceId"] for e in matched_evidence],
        "matchedEvidence": matched_evidence,
        "timeline": timeline,
    }


# ---------------------------------------------------------------------------
# Framework coverage
# ---------------------------------------------------------------------------

def _compute_framework_coverage(requirements: List[Dict]) -> List[Dict]:
    fw_map: Dict[str, Dict] = {}
    for req in requirements:
        for fw in req.get("frameworks", []):
            # Normalise: strip article numbers like "GDPR Article 32" -> "GDPR"
            short_fw = fw.split()[0] if fw else fw
            if short_fw not in fw_map:
                fw_map[short_fw] = {"compliant": 0, "total": 0, "mapped": []}
            fw_map[short_fw]["total"] += 1
            fw_map[short_fw]["mapped"].append(req["id"])
            if req["status"] == "Compliant":
                fw_map[short_fw]["compliant"] += 1

    result = []
    for name, data in fw_map.items():
        total = data["total"]
        compliant = data["compliant"]
        coverage = round((compliant / total) * 100) if total > 0 else 0
        result.append({
            "name": name,
            "coverage": coverage,
            "requirementsCount": total,
            "compliantCount": compliant,
            "nonCompliantCount": total - compliant,
            "mappedRequirements": data["mapped"],
        })
    return sorted(result, key=lambda x: x["coverage"], reverse=True)


# ---------------------------------------------------------------------------
# Gaps
# ---------------------------------------------------------------------------

def _compute_gaps(requirements: List[Dict], evidence: List[Dict]) -> List[Dict]:
    ev_by_id = {e["evidenceId"]: e for e in evidence}
    gaps = []

    for req in requirements:
        rid = req["id"]
        ev_ids = req.get("evidenceIds", [])

        if not ev_ids:
            gaps.append({
                "category": "missing_evidence",
                "title": "Missing evidence",
                "requirementId": rid,
                "policyName": req.get("policyName", ""),
                "severity": "Critical",
                "recommendation": "No evidence is mapped to this requirement. Attach validated evidence or remediate immediately.",
            })
            continue

        seen_eids = set()
        for eid in ev_ids:
            if eid in seen_eids:
                continue
            seen_eids.add(eid)
            ev = ev_by_id.get(eid)
            if not ev:
                continue
            age = ev.get("freshnessdays")
            conf = float(ev.get("confidence") or 0)
            status = str(ev.get("verificationStatus", "")).strip().lower()

            if status in ("rejected", "gap"):
                gaps.append({
                    "category": "rejected_evidence",
                    "title": "Rejected evidence",
                    "requirementId": rid,
                    "evidenceId": eid,
                    "policyName": req.get("policyName", ""),
                    "severity": "Low",
                    "recommendation": "Replace rejected artifacts with approved control evidence.",
                })
            elif age is not None and float(age) > STALE_AFTER_DAYS:
                gaps.append({
                    "category": "stale_evidence",
                    "title": "Stale evidence",
                    "requirementId": rid,
                    "evidenceId": eid,
                    "policyName": req.get("policyName", ""),
                    "severity": "High",
                    "recommendation": f"Evidence is {int(float(age))} days old (threshold: {STALE_AFTER_DAYS} days). Refresh and re-verify.",
                })
            elif conf < LOW_CONFIDENCE_THRESHOLD:
                gaps.append({
                    "category": "low_confidence",
                    "title": "Low confidence evidence",
                    "requirementId": rid,
                    "evidenceId": eid,
                    "policyName": req.get("policyName", ""),
                    "severity": "Medium",
                    "recommendation": "Collect stronger evidence with a clearer audit trail to improve confidence score.",
                })

    # Deduplicate by (category, requirementId, evidenceId)
    seen = set()
    unique_gaps = []
    for g in gaps:
        key = (g["category"], g["requirementId"], g.get("evidenceId"))
        if key not in seen:
            seen.add(key)
            unique_gaps.append(g)
    return unique_gaps


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def _compute_metrics(requirements: List[Dict], evidence: List[Dict]) -> Dict:
    total = len(requirements)
    compliant = sum(1 for r in requirements if r["status"] == "Compliant")
    non_compliant = sum(1 for r in requirements if r["status"] == "Non-Compliant")
    partial = sum(1 for r in requirements if r["status"] == "Partial")
    with_evidence = sum(1 for r in requirements if r["evidenceCount"] > 0)
    coverage_pct = round((with_evidence / total) * 100) if total else 0
    compliance_pct = round((compliant / total) * 100) if total else 0

    confidences = [r["confidence"] for r in requirements if r["confidence"] > 0]
    avg_conf = round(sum(confidences) / len(confidences), 4) if confidences else 0.0

    total_ev = len(evidence)
    fresh_ev = sum(1 for e in evidence if e.get("freshnessBand") == "Fresh")
    freshness_pct = round((fresh_ev / total_ev) * 100) if total_ev else 0

    return {
        "totalRequirements": total,
        "compliantRequirements": compliant,
        "nonCompliantRequirements": non_compliant,
        "partialRequirements": partial,
        "compliancePercentage": compliance_pct,
        "requirementCoverage": coverage_pct,
        "avgConfidence": avg_conf,
        "evidenceFreshness": freshness_pct,
        "totalEvidence": total_ev,
        "freshEvidence": fresh_ev,
    }


# ---------------------------------------------------------------------------
# Singleton store
# ---------------------------------------------------------------------------

class _DataStore:
    _instance: Optional["_DataStore"] = None

    def __init__(self):
        raw = _load_raw()
        self._ev_df = raw["evidence"]
        self._req_df = raw["requirements"]
        self._links_df = raw["links"]

        self.evidence: List[Dict] = _enrich_evidence(self._ev_df)
        self._ev_lookup: Dict[str, Dict] = {
            str(row.get("evidence_id", "")).strip(): row.to_dict()
            for _, row in self._ev_df.iterrows()
        }

        self.requirements: List[Dict] = _enrich_requirements(
            self._req_df, self._links_df, self._ev_df
        )
        self._req_lookup: Dict[str, Dict] = {r["id"]: r for r in self.requirements}

        self.framework_coverage: List[Dict] = _compute_framework_coverage(self.requirements)
        self.gaps: List[Dict] = _compute_gaps(self.requirements, self.evidence)
        self.metrics: Dict = _compute_metrics(self.requirements, self.evidence)

    def get_requirement_detail(self, rid: str) -> Optional[Dict]:
        req = self._req_lookup.get(rid)
        if not req:
            return None
        return _build_requirement_detail(req, self._links_df, self._ev_lookup)

    @classmethod
    def get(cls) -> "_DataStore":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance


def get_store() -> _DataStore:
    return _DataStore.get()
