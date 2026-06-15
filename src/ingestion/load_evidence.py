import pandas as pd
from pathlib import Path


def load_evidence(input_file: str) -> pd.DataFrame:
    """Load evidence artifacts CSV and return a cleaned DataFrame with columns:
    evidence_id, description, timestamp, verification_status, frameworks

    - `description` prefers `evidence_summary` falling back to `requirement_description`.
    - `timestamp` parsed from `collection_date`.
    - `verification_status` uses the `status` column.
    - `frameworks` uses the `framework` column.
    """
    df = pd.read_csv(input_file, dtype=str)

    # Normalize column names to lower-case for robustness
    df.columns = [c.strip() for c in df.columns]

    # Select columns with fallbacks
    evidence_id = df.get('evidence_id')
    description = df.get('evidence_summary') if 'evidence_summary' in df.columns else df.get('requirement_description')
    timestamp_raw = df.get('collection_date') if 'collection_date' in df.columns else df.get('review_date')
    verification_status = df.get('status') if 'status' in df.columns else df.get('verification_status')
    frameworks = df.get('framework') if 'framework' in df.columns else df.get('frameworks')

    evidence_df = pd.DataFrame({
        'evidence_id': evidence_id,
        'description': description,
        'timestamp': pd.to_datetime(timestamp_raw, errors='coerce'),
        'verification_status': verification_status,
        'frameworks': frameworks
    })

    # Ensure columns exist even if source missing
    for col in ['evidence_id', 'description', 'timestamp', 'verification_status', 'frameworks']:
        if col not in evidence_df.columns:
            evidence_df[col] = None

    return evidence_df[['evidence_id', 'description', 'timestamp', 'verification_status', 'frameworks']]


def main():
    root = Path(__file__).resolve().parents[2]
    input_file = root / 'sample_data' / 'evidence_artifacts.csv'

    evidence_df = load_evidence(str(input_file))

    print(f"✓ Loaded {len(evidence_df)} evidence rows from {input_file.name}")
    print("\nSample (first 5 rows):")
    print(evidence_df.head(5).to_string(index=False))
    print("\nDtypes:")
    print(evidence_df.dtypes)

    # return for programmatic use
    return evidence_df


if __name__ == '__main__':
    main()
