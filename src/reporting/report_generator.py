from __future__ import annotations

import json
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.engine.compliance_engine import evaluate_compliance
from src.reporting.narrative_generator import generate_narrative


@dataclass
class ReportEntry:
    requirement_id: str
    requirement: str
    status: str
    evidence: str
    framework: str
    narrative: str
    confidence: float
    confidence_band: str
    similarity: float
    evidence_id: str


def _load_data(root: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    requirements_df = pd.read_csv(root / 'requirements.csv')
    links_df = pd.read_csv(root / 'requirement_evidence_links.csv')
    evidence_df = pd.read_csv(root / 'sample_data' / 'evidence_artifacts.csv')
    evidence_df['description'] = evidence_df['evidence_summary'].fillna(evidence_df['requirement_description'])
    # Normalize column names for compatibility
    if 'collection_date' in evidence_df.columns:
        evidence_df['timestamp'] = evidence_df['collection_date']
    else:
        evidence_df['timestamp'] = evidence_df.get('timestamp', pd.NaT)
    if 'status' in evidence_df.columns:
        evidence_df['verification_status'] = evidence_df['status']
    return requirements_df, links_df, evidence_df


def _build_entries(
    requirements_df: pd.DataFrame,
    links_df: pd.DataFrame,
    evidence_df: pd.DataFrame,
) -> List[ReportEntry]:
    merged = requirements_df.merge(links_df, on='requirement_id', how='left')
    merged = merged.merge(
        evidence_df[['evidence_id', 'description', 'timestamp', 'verification_status', 'framework']],
        on='evidence_id',
        how='left',
    )

    entries: List[ReportEntry] = []
    for _, row in merged.iterrows():
        evidence_record = {
            'evidence_id': row.get('evidence_id'),
            'timestamp': row.get('timestamp'),
            'verification_status': row.get('verification_status'),
        }
        similarity = float(row.get('similarity', 0.0)) if pd.notna(row.get('similarity')) else 0.0
        compliance = evaluate_compliance(evidence_record, similarity)
        frameworks = str(row.get('frameworks', '')).strip()
        evidence_description = str(row.get('description', '')).strip()
        requirement_text = str(row.get('requirement_text', '')).strip()
        status = compliance['status']

        narrative = generate_narrative(
            requirement=requirement_text,
            matched_evidence=evidence_description,
            status=status,
            frameworks=frameworks,
        )

        entries.append(
            ReportEntry(
                requirement_id=str(row.get('requirement_id', '')).strip(),
                requirement=requirement_text,
                status=status,
                evidence=evidence_description,
                framework=frameworks,
                narrative=narrative,
                confidence=float(compliance['confidence']),
                confidence_band=str(compliance['confidence_band']),
                similarity=round(similarity, 4),
                evidence_id=str(row.get('evidence_id', '')).strip(),
            )
        )

    return entries


def _build_summary(entries: List[ReportEntry]) -> Dict[str, Any]:
    status_counts = Counter(entry.status for entry in entries)
    confidence_counts = Counter(entry.confidence_band for entry in entries)
    return {
        'total_requirements': len(entries),
        'status_counts': dict(status_counts),
        'confidence_counts': dict(confidence_counts),
    }


def generate_report(root: Path) -> Dict[str, Any]:
    requirements_df, links_df, evidence_df = _load_data(root)
    entries = _build_entries(requirements_df, links_df, evidence_df)
    summary = _build_summary(entries)

    report = {
        'executive_summary': summary,
        'findings': [asdict(entry) for entry in entries],
    }
    return report


def write_json(report: Dict[str, Any], output_path: Path) -> None:
    output_path.write_text(json.dumps(report, indent=2), encoding='utf-8')


def write_pdf(report: Dict[str, Any], output_path: Path) -> None:
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name='ReportBody',
            parent=styles['BodyText'],
            fontName='Helvetica',
            fontSize=9,
            leading=12,
            alignment=TA_LEFT,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name='ReportHeading',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=12,
            leading=14,
            textColor=colors.HexColor('#1F3A5F'),
            spaceBefore=12,
            spaceAfter=8,
        )
    )

    story = []
    story.append(Paragraph('Compliance Report', styles['Title']))
    story.append(Spacer(1, 12))

    summary = report['executive_summary']
    summary_lines = [
        f"Total Requirements: {summary['total_requirements']}",
        f"Status Counts: {summary['status_counts']}",
        f"Confidence Counts: {summary['confidence_counts']}",
    ]
    story.append(Paragraph('Executive Summary', styles['ReportHeading']))
    for line in summary_lines:
        story.append(Paragraph(line, styles['ReportBody']))

    story.append(Spacer(1, 8))
    story.append(Paragraph('Findings', styles['ReportHeading']))

    for item in report['findings']:
        table_data = [
            ['Requirement', item['requirement']],
            ['Status', item['status']],
            ['Evidence', item['evidence']],
            ['Framework', item['framework']],
            ['Narrative', item['narrative']],
        ]
        table = Table(table_data, colWidths=[90, 430])
        table.setStyle(
            TableStyle(
                [
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8EEF5')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#B7C3D0')),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8.5),
                    ('LEADING', (0, 0), (-1, -1), 11),
                    ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#F7FAFC')]),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 10))

    doc = SimpleDocTemplate(str(output_path), pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    doc.build(story)


def main() -> None:
    root = PROJECT_ROOT
    report = generate_report(root)

    json_path = root / 'report.json'
    pdf_path = root / 'report.pdf'

    write_json(report, json_path)
    write_pdf(report, pdf_path)

    print(f"Wrote {json_path.name}")
    print(f"Wrote {pdf_path.name}")
    print(json.dumps(report['executive_summary'], indent=2))


if __name__ == '__main__':
    main()
