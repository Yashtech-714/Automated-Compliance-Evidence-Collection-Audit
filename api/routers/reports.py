"""api/routers/reports.py – Report generation and export endpoints."""
from __future__ import annotations
import json
from io import BytesIO
from fastapi import APIRouter
from fastapi.responses import StreamingResponse, JSONResponse
from api.data_loader import get_store

router = APIRouter(tags=["reports"])


def _build_report(store):
    m = store.metrics
    return {
        "executiveSummary": {
            "compliancePercentage": m["compliancePercentage"],
            "requirementCoverage": m["requirementCoverage"],
            "evidenceFreshness": m["evidenceFreshness"],
            "avgConfidence": m["avgConfidence"],
            "totalRequirements": m["totalRequirements"],
            "compliantRequirements": m["compliantRequirements"],
            "nonCompliantRequirements": m["nonCompliantRequirements"],
            "partialRequirements": m["partialRequirements"],
            "totalEvidence": m["totalEvidence"],
            "freshEvidence": m["freshEvidence"],
        },
        "requirements": store.requirements,
        "frameworkCoverage": store.framework_coverage,
        "gaps": store.gaps,
    }


@router.get("/reports")
def get_report():
    store = get_store()
    return _build_report(store)


@router.post("/export/json")
def export_json():
    store = get_store()
    report = _build_report(store)
    content = json.dumps(report, indent=2, ensure_ascii=False)
    return StreamingResponse(
        BytesIO(content.encode("utf-8")),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=compliance_report.json"},
    )


@router.post("/export/pdf")
def export_pdf():
    """Generate a PDF compliance report using ReportLab."""
    store = get_store()
    report = _build_report(store)
    summary = report["executiveSummary"]
    reqs = report["requirements"]

    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT, TA_CENTER
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

        buf = BytesIO()
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle("Body9", parent=styles["BodyText"], fontName="Helvetica", fontSize=9, leading=12))
        styles.add(ParagraphStyle("Head12", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=14, textColor=colors.HexColor("#1F3A5F"), spaceBefore=10, spaceAfter=6))

        story = [Paragraph("Compliance Evidence Report", styles["Title"]), Spacer(1, 10)]

        # Executive summary table
        story.append(Paragraph("Executive Summary", styles["Head12"]))
        summary_table_data = [
            ["Metric", "Value"],
            ["Compliance %", f"{summary['compliancePercentage']}%"],
            ["Requirement Coverage", f"{summary['requirementCoverage']}%"],
            ["Evidence Freshness", f"{summary['evidenceFreshness']}%"],
            ["Average Confidence", f"{round(summary['avgConfidence'] * 100, 1)}%"],
            ["Total Requirements", str(summary["totalRequirements"])],
            ["Total Evidence", str(summary["totalEvidence"])],
        ]
        t = Table(summary_table_data, colWidths=[200, 200])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3A5F")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B7C3D0")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(t)
        story.append(Spacer(1, 12))

        # Requirements table
        story.append(Paragraph("Requirements Report", styles["Head12"]))
        req_data = [["ID", "Policy", "Status", "Evidence", "Confidence"]]
        for r in reqs:
            req_data.append([
                r["id"], r["policyName"][:35],
                r["status"], str(r["evidenceCount"]),
                f"{round(r['confidence'] * 100, 1)}%",
            ])
        rt = Table(req_data, colWidths=[70, 180, 80, 60, 70])
        rt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3A5F")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B7C3D0")),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(rt)

        doc = SimpleDocTemplate(buf, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        doc.build(story)
        buf.seek(0)

        return StreamingResponse(
            buf,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=compliance_report.pdf"},
        )
    except ImportError:
        return JSONResponse(status_code=500, content={"error": "reportlab not installed"})
