import sqlite3
import json
from typing import Optional


def init_db(db_path: str = ".cache/compliance.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS requirements (
            requirement_id TEXT PRIMARY KEY,
            policy_name TEXT,
            requirement_text TEXT,
            scope TEXT,
            audit_frequency TEXT,
            frameworks TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS evidence (
            evidence_id TEXT PRIMARY KEY,
            description TEXT,
            collection_date TEXT,
            verification_status TEXT,
            frameworks TEXT,
            metadata TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS embeddings (
            entity_id TEXT PRIMARY KEY,
            text TEXT,
            vector BLOB,
            dtype TEXT,
            shape TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS links (
            requirement_id TEXT,
            evidence_id TEXT,
            similarity REAL,
            PRIMARY KEY (requirement_id, evidence_id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS decisions (
            requirement_id TEXT PRIMARY KEY,
            status TEXT,
            confidence REAL,
            explanation TEXT,
            updated_at TEXT
        )
        """
    )

    conn.commit()
    return conn


def upsert_requirements(conn: sqlite3.Connection, rows):
    cur = conn.cursor()
    cur.executemany(
        """
        INSERT OR REPLACE INTO requirements
        (requirement_id, policy_name, requirement_text, scope, audit_frequency, frameworks)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()


def upsert_evidence(conn: sqlite3.Connection, rows):
    cur = conn.cursor()
    cur.executemany(
        """
        INSERT OR REPLACE INTO evidence
        (evidence_id, description, collection_date, verification_status, frameworks, metadata)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()


def upsert_links(conn: sqlite3.Connection, rows):
    cur = conn.cursor()
    cur.executemany(
        """
        INSERT OR REPLACE INTO links
        (requirement_id, evidence_id, similarity)
        VALUES (?, ?, ?)
        """,
        rows,
    )
    conn.commit()


def get_counts(conn: sqlite3.Connection):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM requirements")
    r = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM evidence")
    e = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM links")
    l = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM embeddings")
    m = cur.fetchone()[0]
    return {"requirements": r, "evidence": e, "links": l, "embeddings": m}
