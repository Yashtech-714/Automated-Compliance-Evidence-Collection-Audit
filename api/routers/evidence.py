"""api/routers/evidence.py – Evidence list with freshness information."""
from __future__ import annotations
from fastapi import APIRouter
from api.data_loader import get_store

router = APIRouter(prefix="/evidence", tags=["evidence"])


@router.get("")
def list_evidence():
    store = get_store()
    return store.evidence
