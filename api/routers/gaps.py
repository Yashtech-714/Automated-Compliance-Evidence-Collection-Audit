"""api/routers/gaps.py – Gap analysis engine API."""
from __future__ import annotations
from fastapi import APIRouter
from api.data_loader import get_store

router = APIRouter(prefix="/gaps", tags=["gaps"])


@router.get("")
def list_gaps():
    store = get_store()
    return store.gaps


@router.get("/summary")
def gap_summary():
    store = get_store()
    gaps = store.gaps
    categories = ["missing_evidence", "stale_evidence", "low_confidence", "rejected_evidence"]
    labels = {
        "missing_evidence": "Missing Evidence",
        "stale_evidence": "Stale Evidence",
        "low_confidence": "Low Confidence",
        "rejected_evidence": "Rejected Evidence",
    }
    return {
        cat: {
            "count": sum(1 for g in gaps if g["category"] == cat),
            "label": labels[cat],
            "items": [g for g in gaps if g["category"] == cat],
        }
        for cat in categories
    }
