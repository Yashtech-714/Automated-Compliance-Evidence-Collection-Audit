"""api/routers/frameworks.py – Framework coverage engine."""
from __future__ import annotations
import csv
from pathlib import Path
from fastapi import APIRouter
from api.data_loader import get_store

router = APIRouter(prefix="/frameworks", tags=["frameworks"])
ROOT = Path(__file__).resolve().parents[2]


@router.get("")
def list_frameworks():
    store = get_store()
    coverage = store.framework_coverage

    # Persist results to framework_summary.csv
    summary_path = ROOT / "framework_summary.csv"
    try:
        with open(summary_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "coverage", "requirementsCount", "compliantCount", "nonCompliantCount"])
            writer.writeheader()
            for fw in coverage:
                writer.writerow({
                    "name": fw["name"],
                    "coverage": fw["coverage"],
                    "requirementsCount": fw["requirementsCount"],
                    "compliantCount": fw["compliantCount"],
                    "nonCompliantCount": fw["nonCompliantCount"],
                })
    except Exception:
        pass

    return coverage
