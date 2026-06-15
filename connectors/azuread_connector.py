"""
connectors/azuread_connector.py
--------------------------------
Mock Azure Active Directory connector.

Generates realistic sample evidence records simulating data that would be
collected from Azure AD audit logs and access reviews. In production this
would use the Microsoft Graph API (azure-identity + msgraph-core).

Usage:
    python connectors/azuread_connector.py
    python connectors/azuread_connector.py --n 25 --output evidence_azuread.csv
"""
from __future__ import annotations

import argparse
import csv
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Dict

random.seed(99)

EVENT_TEMPLATES = [
    {
        "event_category": "MFA_ENROLLMENT",
        "evidence_type": "Access_Review",
        "requirement_hint": "Multi-factor authentication for admin access",
        "framework": "NIST",
        "confidence_range": (0.84, 0.97),
        "summary_template": "Azure AD MFA enrollment verified for {user}. Conditional access policy enforced for privileged role assignment.",
    },
    {
        "event_category": "ACCESS_REVIEW_COMPLETED",
        "evidence_type": "Review_Log",
        "requirement_hint": "Principle of least privilege access review",
        "framework": "SOX",
        "confidence_range": (0.75, 0.93),
        "summary_template": "Azure AD access review completed for {user}. {n_accounts} accounts reviewed; {n_revoked} access rights revoked.",
    },
    {
        "event_category": "PRIVILEGED_IDENTITY_CHANGE",
        "evidence_type": "Audit_Log",
        "requirement_hint": "Privileged account management",
        "framework": "ISO27001",
        "confidence_range": (0.80, 0.95),
        "summary_template": "Privileged Identity Management (PIM) role assignment change for {user} logged in Azure AD audit.",
    },
    {
        "event_category": "SIGN_IN_RISK_DETECTED",
        "evidence_type": "Risk_Report",
        "requirement_hint": "Anomalous access monitoring",
        "framework": "GDPR",
        "confidence_range": (0.70, 0.88),
        "summary_template": "Azure AD Identity Protection risk event detected for {user}. Sign-in from unusual location flagged and reviewed.",
    },
    {
        "event_category": "CONDITIONAL_ACCESS_POLICY",
        "evidence_type": "Configuration_Snapshot",
        "requirement_hint": "Conditional access policy enforcement",
        "framework": "NIST",
        "confidence_range": (0.82, 0.96),
        "summary_template": "Conditional access policy snapshot for {user} captured. MFA required for all cloud app access.",
    },
    {
        "event_category": "GROUP_MEMBERSHIP_CHANGE",
        "evidence_type": "Access_Report",
        "requirement_hint": "Role-based access control",
        "framework": "PCI-DSS",
        "confidence_range": (0.77, 0.91),
        "summary_template": "Azure AD group membership change for {user} logged. Security group modified to align with RBAC policy.",
    },
    {
        "event_category": "PASSWORD_RESET_POLICY",
        "evidence_type": "Policy_Snapshot",
        "requirement_hint": "Password and credential management",
        "framework": "CIS",
        "confidence_range": (0.78, 0.92),
        "summary_template": "Azure AD password reset policy enforcement verified for {user}. SSPR and complexity requirements confirmed.",
    },
    {
        "event_category": "GUEST_ACCESS_REVIEW",
        "evidence_type": "Review_Log",
        "requirement_hint": "External user access governance",
        "framework": "GDPR",
        "confidence_range": (0.73, 0.89),
        "summary_template": "Azure AD guest access review completed. {n_guests} guest accounts reviewed; data access scope verified.",
    },
]

USERS = [
    "admin-alice@company.com",
    "admin-bob@company.com",
    "svc-compliance@company.com",
    "devops-lead@company.com",
    "data-analyst@company.com",
    "security-ops@company.com",
]

COLLECTORS = [
    ("Azure Identity Bot", "azure-identity-bot@company.com"),
    ("ComplianceAgent", "compliance-agent@company.com"),
    ("AzureSecurityCenter", "asc-noreply@microsoft.com"),
]

REVIEWERS = [
    ("Priya Sharma", "priya.sharma@company.com"),
    ("Arjun Mehta", "arjun.mehta@company.com"),
    ("Chen Wei", "chen.wei@company.com"),
]


def generate_azuread_evidence(n: int = 20) -> List[Dict]:
    records = []
    today = datetime.now(timezone.utc)

    for i in range(n):
        tmpl = random.choice(EVENT_TEMPLATES)
        user = random.choice(USERS)
        collector = random.choice(COLLECTORS)
        reviewer = random.choice(REVIEWERS)

        days_ago = random.randint(3, 110)
        collection_dt = today - timedelta(days=days_ago)
        review_dt = collection_dt + timedelta(days=random.randint(1, 10))

        confidence = round(random.uniform(*tmpl["confidence_range"]), 2)
        freshness_days = days_ago
        status = "Approved" if confidence >= 0.82 else ("Needs_Review" if confidence >= 0.68 else "Needs_Update")

        # Fill in template variables
        summary = tmpl["summary_template"].format(
            user=user,
            n_accounts=random.randint(20, 150),
            n_revoked=random.randint(1, 10),
            n_guests=random.randint(5, 40),
        )

        records.append({
            "evidence_id": f"AAD{str(i).zfill(5)}",
            "requirement_id": f"REQ{random.randint(1, 999):03d}",
            "requirement_description": tmpl["requirement_hint"],
            "framework": tmpl["framework"],
            "evidence_type": tmpl["evidence_type"],
            "collected_by": collector[0],
            "collector_email": collector[1],
            "collection_date": collection_dt.strftime("%Y-%m-%d"),
            "freshness_days": freshness_days,
            "evidence_summary": summary,
            "reviewed_by": reviewer[0],
            "reviewer_email": reviewer[1],
            "review_date": review_dt.strftime("%Y-%m-%d"),
            "evidence_location": f"AzureAD/AuditLogs/{collection_dt.year}/{collection_dt.month:02d}/{uuid.uuid4().hex[:8]}",
            "confidence_score": confidence,
            "status": status,
            "anomaly_marker": "RISK_DETECTED" if tmpl["event_category"] == "SIGN_IN_RISK_DETECTED" else "",
            "source_connector": "AZURE_AD",
            "event_category": tmpl["event_category"],
            "principal": user,
            "tenant_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
        })

    return records


def save_to_csv(records: List[Dict], output_path: Path) -> None:
    if not records:
        return
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)


def main() -> None:
    parser = argparse.ArgumentParser(description="Azure Active Directory mock evidence connector")
    parser.add_argument("--n", type=int, default=20, help="Number of evidence records to generate")
    parser.add_argument("--output", type=str, default="evidence_azuread.csv", help="Output CSV file")
    args = parser.parse_args()

    records = generate_azuread_evidence(args.n)
    output_path = Path(args.output)
    save_to_csv(records, output_path)

    print(f"[OK] Generated {len(records)} Azure AD evidence records -> {output_path}")
    print("\nSample record:")
    r = records[0]
    for k, v in r.items():
        print(f"  {k:25s}: {v}")


if __name__ == "__main__":
    main()
