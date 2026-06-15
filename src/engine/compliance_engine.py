from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional

import pandas as pd


def _to_timestamp(value: Any) -> pd.Timestamp:
    """Convert a value to a timezone-naive pandas Timestamp."""
    timestamp = pd.to_datetime(value, errors='coerce')
    if pd.isna(timestamp):
        return pd.NaT
    if getattr(timestamp, 'tzinfo', None) is not None:
        timestamp = timestamp.tz_convert(None)
    return timestamp


def _confidence_from_similarity(similarity: float) -> float:
    """Normalize/round similarity into a confidence score."""
    if similarity is None:
        return 0.0
    return round(float(similarity), 2)


def _confidence_band(similarity: float) -> str:
    if similarity > 0.8:
        return 'High confidence'
    if similarity >= 0.6:
        return 'Medium confidence'
    return 'Low confidence'


def evaluate_compliance(
    evidence_record: Dict[str, Any],
    similarity: float,
    *,
    reference_date: Optional[Any] = None,
    stale_after_days: int = 30,
) -> Dict[str, Any]:
    """Evaluate one evidence item against the compliance rules.

    Rules:
    - If verification_status == "gap" (case-insensitive) => NON COMPLIANT
    - If evidence is older than `stale_after_days` => STALE
    - Otherwise => COMPLIANT

    Confidence is derived from cosine similarity.
    """
    verification_status = str(evidence_record.get('verification_status', '')).strip().lower()
    timestamp = _to_timestamp(evidence_record.get('timestamp'))
    reference_timestamp = _to_timestamp(reference_date) if reference_date is not None else pd.Timestamp(datetime.now(timezone.utc).replace(tzinfo=None))

    if verification_status == 'gap':
        status = 'NON COMPLIANT'
    elif pd.isna(timestamp):
        status = 'STALE'
    else:
        age_days = (reference_timestamp - timestamp).days
        status = 'STALE' if age_days > stale_after_days else 'COMPLIANT'

    confidence = _confidence_from_similarity(similarity)
    confidence_band = _confidence_band(confidence)

    return {
        'status': status,
        'confidence': confidence,
        'confidence_band': confidence_band,
    }


def main() -> None:
    """Tiny smoke test for the engine."""
    examples = [
        {
            'evidence_record': {
                'evidence_id': 'EVD-001',
                'timestamp': '2026-06-01',
                'verification_status': 'approved',
            },
            'similarity': 0.92,
        },
        {
            'evidence_record': {
                'evidence_id': 'EVD-002',
                'timestamp': '2026-02-01',
                'verification_status': 'approved',
            },
            'similarity': 0.74,
        },
        {
            'evidence_record': {
                'evidence_id': 'EVD-003',
                'timestamp': '2026-06-10',
                'verification_status': 'gap',
            },
            'similarity': 0.88,
        },
    ]

    for example in examples:
        result = evaluate_compliance(example['evidence_record'], example['similarity'])
        print(example['evidence_record']['evidence_id'], result)


if __name__ == '__main__':
    main()
