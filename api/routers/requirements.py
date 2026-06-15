"""api/routers/requirements.py – Requirements list and detail endpoints."""
from __future__ import annotations
from fastapi import APIRouter, HTTPException
from api.data_loader import get_store

router = APIRouter(prefix="/requirements", tags=["requirements"])


@router.get("")
def list_requirements():
    store = get_store()
    return store.requirements


@router.get("/{requirement_id}")
def get_requirement(requirement_id: str):
    store = get_store()
    detail = store.get_requirement_detail(requirement_id)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"Requirement '{requirement_id}' not found")
    return detail
