import { delay, hasBackend, apiClient } from './api';
import { reportData } from '../utils/mockData';
import type { ReportData } from '../types';

export async function getReport(): Promise<ReportData> {
  if (hasBackend) {
    const response = await apiClient.get('/reports');
    return response.data.data ?? response.data;
  }

  return delay(reportData);
}

function downloadFile(name: string, content: string, type: string) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = name;
  link.click();
  URL.revokeObjectURL(url);
}

export async function exportReportJson(report: ReportData): Promise<void> {
  if (hasBackend) {
    const response = await apiClient.post('/export/json', {}, { responseType: 'blob' });
    const url = URL.createObjectURL(new Blob([response.data], { type: 'application/json' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'compliance_report.json';
    link.click();
    URL.revokeObjectURL(url);
    return;
  }
  downloadFile('compliance_report.json', JSON.stringify(report, null, 2), 'application/json');
}

export async function exportReportPdf(report: ReportData): Promise<void> {
  if (hasBackend) {
    const response = await apiClient.post('/export/pdf', {}, { responseType: 'blob' });
    const url = URL.createObjectURL(new Blob([response.data], { type: 'application/pdf' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'compliance_report.pdf';
    link.click();
    URL.revokeObjectURL(url);
    return;
  }
  // Fallback: open print dialog
  const html = `
    <html>
      <head>
        <title>Compliance Report</title>
        <style>
          body { font-family: Arial, sans-serif; padding: 32px; color: #0f172a; }
          h1, h2 { color: #1d4ed8; }
          table { width: 100%; border-collapse: collapse; margin-top: 16px; }
          th, td { border: 1px solid #cbd5e1; padding: 8px; text-align: left; font-size: 12px; }
        </style>
      </head>
      <body>
        <h1>Compliance Report</h1>
        <h2>Executive Summary</h2>
        <p>Compliance Percentage: ${report.executiveSummary.compliancePercentage}%</p>
        <p>Requirement Coverage: ${report.executiveSummary.requirementCoverage}%</p>
        <p>Evidence Freshness: ${report.executiveSummary.evidenceFreshness}%</p>
        <h2>Requirements</h2>
        <table>
          <thead><tr><th>Requirement</th><th>Status</th><th>Frameworks</th></tr></thead>
          <tbody>
            ${report.requirements
              .map((item) => `<tr><td>${item.id}</td><td>${item.status}</td><td>${item.frameworks.join(', ')}</td></tr>`)
              .join('')}
          </tbody>
        </table>
      </body>
    </html>
  `;
  const printWindow = window.open('', '_blank', 'width=1200,height=800');
  if (printWindow) {
    printWindow.document.write(html);
    printWindow.document.close();
    printWindow.focus();
    printWindow.print();
  }
}
