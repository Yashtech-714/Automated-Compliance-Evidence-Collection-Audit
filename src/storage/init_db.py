import os
import pandas as pd
from pathlib import Path
from .sqlite_store import init_db, upsert_requirements, upsert_evidence, upsert_links, get_counts


def _read_csv_if_exists(path):
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception:
            return pd.read_csv(path, encoding='utf-8', on_bad_lines='skip')
    return None


def main():
    root = Path.cwd()
    db_dir = root / ".cache"
    db_dir.mkdir(exist_ok=True)
    conn = init_db(str(db_dir / "compliance.db"))

    # requirements.csv may be under src/parser or at repo root
    candidates = [root / "src" / "parser" / "requirements.csv", root / "requirements.csv"]
    req_df = None
    for c in candidates:
        if c.exists():
            req_df = _read_csv_if_exists(c)
            break

    if req_df is not None:
        rows = []
        for _, r in req_df.fillna("").iterrows():
            rows.append((r.get("requirement_id"), r.get("policy_name"), r.get("requirement_text"), r.get("scope"), r.get("audit_frequency"), r.get("frameworks")))
        upsert_requirements(conn, rows)

    evidence_path = root / "sample_data" / "evidence_artifacts.csv"
    ev_df = _read_csv_if_exists(evidence_path)
    if ev_df is not None:
        rows = []
        for _, r in ev_df.fillna("").iterrows():
            rows.append((r.get("evidence_id"), r.get("description"), r.get("collection_date") or r.get("timestamp"), r.get("status") or r.get("verification_status"), r.get("frameworks"), None))
        upsert_evidence(conn, rows)

    links_path = root / "requirement_evidence_links.csv"
    links_df = _read_csv_if_exists(links_path)
    if links_df is not None:
        rows = []
        for _, r in links_df.iterrows():
            rows.append((r.get("requirement_id"), r.get("evidence_id"), float(r.get("similarity") or 0.0)))
        upsert_links(conn, rows)

    counts = get_counts(conn)
    print("DB populated at:", str(db_dir / "compliance.db"))
    print(counts)


if __name__ == "__main__":
    main()
