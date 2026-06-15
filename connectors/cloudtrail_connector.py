"""
connectors/cloudtrail_connector.py
-----------------------------------
Mock AWS CloudTrail connector.

Generates realistic sample evidence records simulating data that would be
collected from AWS CloudTrail logs. In production this would use boto3 to
query real CloudTrail events.

Usage:
    python connectors/cloudtrail_connector.py
    python connectors/cloudtrail_connector.py --output evidence_cloudtrail.csv
"""
from __future__ import annotations

import argparse
import csv
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Dict

# Seed for reproducibility
random.seed(42)

EVENT_TEMPLATES = [
    {
        "event_name": "PutBucketEncryption",
        "resource_type": "S3Bucket",
        "evidence_type": "Encryption_Cert",
        "requirement_hint": "Data at rest encryption",
        "framework": "NIST",
        "confidence_range": (0.85, 0.97),
        "summary_template": "S3 bucket {resource} configured with AES-256 server-side encryption via CloudTrail event PutBucketEncryption.",
    },
    {
        "event_name": "RotateKey",
        "resource_type": "KMSKey",
        "evidence_type": "Key_Rotation_Log",
        "requirement_hint": "Encryption key rotation",
        "framework": "NIST",
        "confidence_range": (0.88, 0.96),
        "summary_template": "KMS key {resource} rotation event detected. Key rotation policy confirmed via AWS CloudTrail audit log.",
    },
    {
        "event_name": "CreateTrail",
        "resource_type": "CloudTrail",
        "evidence_type": "Audit_Log",
        "requirement_hint": "Audit logging",
        "framework": "SOX",
        "confidence_range": (0.80, 0.94),
        "summary_template": "CloudTrail trail {resource} created/updated. Multi-region logging enabled. Log validation active.",
    },
    {
        "event_name": "AuthorizeSecurityGroupIngress",
        "resource_type": "SecurityGroup",
        "evidence_type": "Network_Policy",
        "requirement_hint": "Network access control",
        "framework": "PCI-DSS",
        "confidence_range": (0.75, 0.90),
        "summary_template": "Security group {resource} ingress rule change logged. Least-privilege network policy enforced.",
    },
    {
        "event_name": "ConsoleLogin",
        "resource_type": "IAMUser",
        "evidence_type": "Access_Report",
        "requirement_hint": "MFA for admin access",
        "framework": "NIST",
        "confidence_range": (0.82, 0.95),
        "summary_template": "IAM user {resource} console login with MFA verified. Event logged from CloudTrail.",
    },
    {
        "event_name": "DeleteObject",
        "resource_type": "S3Object",
        "evidence_type": "Retention_Snapshot",
        "requirement_hint": "Data retention and disposal",
        "framework": "GDPR",
        "confidence_range": (0.70, 0.88),
        "summary_template": "S3 object deletion event for {resource} logged. Lifecycle policy triggered secure deletion per retention policy.",
    },
    {
        "event_name": "PutBucketPolicy",
        "resource_type": "S3Bucket",
        "evidence_type": "Configuration_Snapshot",
        "requirement_hint": "Access control policy",
        "framework": "ISO27001",
        "confidence_range": (0.78, 0.93),
        "summary_template": "Bucket policy update for {resource} logged. Public access block confirmed active.",
    },
    {
        "event_name": "EnableMFADevice",
        "resource_type": "IAMUser",
        "evidence_type": "Access_Review",
        "requirement_hint": "Multi-factor authentication",
        "framework": "SOX",
        "confidence_range": (0.86, 0.97),
        "summary_template": "MFA device enabled for IAM user {resource}. Compliant with administrative access control policy.",
    },
]

RESOURCES = [
    "arn:aws:s3:::prod-data-bucket-01",
    "arn:aws:kms:us-east-1:123456789012:key/mrk-abc123",
    "arn:aws:cloudtrail:us-east-1:123456789012:trail/main-trail",
    "sg-0a1b2c3d4e5f67890",
    "arn:aws:iam::123456789012:user/admin-alice",
    "arn:aws:s3:::archived-records-2025",
    "arn:aws:s3:::compliance-artifacts",
]

COLLECTORS = [
    ("SecurityBot", "securitybot@company.com"),
    ("ComplianceAgent", "compliance-agent@company.com"),
    ("AWSAuditService", "aws-audit@company.com"),
]

REVIEWERS = [
    ("Sarah Johnson", "sarah.johnson@company.com"),
    ("Raj Patel", "raj.patel@company.com"),
    ("Maria Chen", "maria.chen@company.com"),
]


def generate_cloudtrail_evidence(n: int = 20) -> List[Dict]:
    records = []
    today = datetime.now(timezone.utc)

    for i in range(n):
        tmpl = random.choice(EVENT_TEMPLATES)
        resource = random.choice(RESOURCES)
        collector = random.choice(COLLECTORS)
        reviewer = random.choice(REVIEWERS)

        # Collection date: 5–120 days ago
        days_ago = random.randint(5, 120)
        collection_dt = today - timedelta(days=days_ago)
        review_dt = collection_dt + timedelta(days=random.randint(1, 14))

        confidence = round(random.uniform(*tmpl["confidence_range"]), 2)
        freshness_days = days_ago
        status = "Approved" if confidence >= 0.80 else ("Needs_Review" if confidence >= 0.65 else "Needs_Update")

        records.append({
            "evidence_id": f"CTR{str(i).zfill(5)}",
            "requirement_id": f"REQ{random.randint(1, 999):03d}",
            "requirement_description": tmpl["requirement_hint"],
            "framework": tmpl["framework"],
            "evidence_type": tmpl["evidence_type"],
            "collected_by": collector[0],
            "collector_email": collector[1],
            "collection_date": collection_dt.strftime("%Y-%m-%d"),
            "freshness_days": freshness_days,
            "evidence_summary": tmpl["summary_template"].format(resource=resource),
            "reviewed_by": reviewer[0],
            "reviewer_email": reviewer[1],
            "review_date": review_dt.strftime("%Y-%m-%d"),
            "evidence_location": f"CloudTrail/Logs/{collection_dt.year}/{collection_dt.month:02d}/{uuid.uuid4().hex[:8]}",
            "confidence_score": confidence,
            "status": status,
            "anomaly_marker": "CLOUDTRAIL_AUTOMATED" if random.random() < 0.2 else "",
            "source_connector": "AWS_CLOUDTRAIL",
            "event_name": tmpl["event_name"],
            "resource_arn": resource,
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
    parser = argparse.ArgumentParser(description="AWS CloudTrail mock evidence connector")
    parser.add_argument("--n", type=int, default=20, help="Number of evidence records to generate")
    parser.add_argument("--output", type=str, default="evidence_cloudtrail.csv", help="Output CSV file")
    args = parser.parse_args()

    records = generate_cloudtrail_evidence(args.n)
    output_path = Path(args.output)
    save_to_csv(records, output_path)

    print(f"[OK] Generated {len(records)} CloudTrail evidence records -> {output_path}")
    print("\nSample record:")
    r = records[0]
    for k, v in r.items():
        print(f"  {k:25s}: {v}")


if __name__ == "__main__":
    main()
