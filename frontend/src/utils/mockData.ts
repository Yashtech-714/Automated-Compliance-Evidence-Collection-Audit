import type {
  DashboardChartData,
  DashboardMetrics,
  EvidenceRecord,
  FrameworkCoverageRecord,
  RequirementDetail,
  RequirementRecord,
  RiskItem,
  ReportData,
  TimelineEvent,
} from '../types';

const requirementTimeline = (id: string, label: string): TimelineEvent[] => [
  { timestamp: '2026-06-01', label: 'Evidence collected', detail: `${label} evidence collection completed for ${id}.`, status: 'Compliant' },
  { timestamp: '2026-06-07', label: 'Verification review', detail: 'Compliance analyst reviewed evidence freshness and control mapping.', status: 'Verified' },
  { timestamp: '2026-06-10', label: 'Narrative generated', detail: 'Auditor narrative was prepared for reporting.', status: 'Compliant' },
];

export const requirements: RequirementRecord[] = [
  { id: '001-REQ1', policyName: 'Data Encryption and Protection', requirementText: 'All data at rest must be encrypted using AES-256 or stronger.', scope: 'Databases, file storage, backups', auditFrequency: 'Monthly', frameworks: ['GDPR', 'NIST', 'PCI-DSS'], status: 'Compliant', evidenceCount: 3, confidence: 0.92 },
  { id: '001-REQ2', policyName: 'Data Encryption and Protection', requirementText: 'Encryption keys must be rotated at least annually.', scope: 'All encryption keys', auditFrequency: 'Quarterly', frameworks: ['NIST', 'ISO27001'], status: 'Partial', evidenceCount: 2, confidence: 0.74 },
  { id: '001-REQ3', policyName: 'Data Encryption and Protection', requirementText: 'Data in transit must use TLS 1.2 or higher.', scope: 'All network communications involving sensitive data', auditFrequency: 'Continuous', frameworks: ['GDPR', 'NIST'], status: 'Compliant', evidenceCount: 4, confidence: 0.86 },
  { id: '002-REQ1', policyName: 'Access Control and Identity Management', requirementText: 'Administrative access requires multi-factor authentication.', scope: 'All administrative accounts', auditFrequency: 'Daily', frameworks: ['NIST', 'SOX'], status: 'Compliant', evidenceCount: 3, confidence: 0.89 },
  { id: '002-REQ2', policyName: 'Access Control and Identity Management', requirementText: 'Access must follow the principle of least privilege.', scope: 'All user access rights', auditFrequency: 'Quarterly', frameworks: ['NIST', 'SOX', 'ISO27001'], status: 'Partial', evidenceCount: 2, confidence: 0.71 },
  { id: '002-REQ3', policyName: 'Access Control and Identity Management', requirementText: 'Privileged accounts must not be used for personal work.', scope: 'Admin, root, service accounts', auditFrequency: 'Monthly', frameworks: ['SOX', 'CIS'], status: 'Non-Compliant', evidenceCount: 1, confidence: 0.54 },
  { id: '003-REQ1', policyName: 'Audit Logging and Monitoring', requirementText: 'All access to sensitive data must be logged.', scope: 'Databases, file systems, APIs', auditFrequency: 'Daily', frameworks: ['GDPR', 'NIST', 'SOX'], status: 'Compliant', evidenceCount: 5, confidence: 0.94 },
  { id: '003-REQ2', policyName: 'Audit Logging and Monitoring', requirementText: 'Logs must be retained for a minimum of 90 days.', scope: 'All security-relevant logs', auditFrequency: 'Monthly', frameworks: ['NIST', 'PCI-DSS'], status: 'Partial', evidenceCount: 2, confidence: 0.63 },
  { id: '003-REQ3', policyName: 'Audit Logging and Monitoring', requirementText: 'Log access must be restricted and monitored.', scope: 'All log files and systems', auditFrequency: 'Weekly', frameworks: ['NIST', 'ISO27001'], status: 'Non-Compliant', evidenceCount: 1, confidence: 0.48 },
  { id: '004-REQ1', policyName: 'Vulnerability Management', requirementText: 'Critical vulnerabilities must be remediated within 14 days.', scope: 'All production assets', auditFrequency: 'Weekly', frameworks: ['NIST', 'ISO27001'], status: 'Compliant', evidenceCount: 4, confidence: 0.9 },
  { id: '004-REQ2', policyName: 'Vulnerability Management', requirementText: 'Asset inventory must be reviewed monthly.', scope: 'All in-scope assets', auditFrequency: 'Monthly', frameworks: ['NIST'], status: 'Compliant', evidenceCount: 2, confidence: 0.87 },
  { id: '005-REQ1', policyName: 'Data Retention and Disposal', requirementText: 'Records older than the retention period must be securely deleted.', scope: 'Archived records', auditFrequency: 'Quarterly', frameworks: ['GDPR', 'SOX'], status: 'Partial', evidenceCount: 2, confidence: 0.69 },
  { id: '005-REQ2', policyName: 'Data Retention and Disposal', requirementText: 'Legal holds must be documented and approved.', scope: 'Case and litigation records', auditFrequency: 'As Needed', frameworks: ['SOX'], status: 'Compliant', evidenceCount: 1, confidence: 0.84 },
  { id: '006-REQ1', policyName: 'Business Continuity', requirementText: 'Backups must be tested at least twice per year.', scope: 'All critical services', auditFrequency: 'Semi-Annual', frameworks: ['ISO27001', 'NIST'], status: 'Compliant', evidenceCount: 3, confidence: 0.91 },
];

export const evidence: EvidenceRecord[] = [
  { evidenceId: 'EVD00001', sourceSystem: 'AWS KMS', evidenceType: 'Configuration Snapshot', timestamp: '2026-06-10T09:00:00Z', verificationStatus: 'Verified', confidence: 0.94, requirementId: '001-REQ1', summary: 'AES-256 encryption enabled on all storage volumes.', freshnessdays: 5, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00002', sourceSystem: 'Key Management Service', evidenceType: 'Audit Log', timestamp: '2026-05-27T13:30:00Z', verificationStatus: 'Verified', confidence: 0.81, requirementId: '001-REQ2', summary: 'Annual key rotation confirmed in the log history.', freshnessdays: 19, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00003', sourceSystem: 'Network Security Scanner', evidenceType: 'Scan Report', timestamp: '2026-06-12T11:15:00Z', verificationStatus: 'Verified', confidence: 0.89, requirementId: '001-REQ3', summary: 'TLS 1.2 enforced across sensitive network paths.', freshnessdays: 3, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00004', sourceSystem: 'Azure AD', evidenceType: 'Access Review', timestamp: '2026-06-11T08:20:00Z', verificationStatus: 'Pending', confidence: 0.76, requirementId: '002-REQ1', summary: 'MFA enabled for privileged accounts; one exception pending.', freshnessdays: 4, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00005', sourceSystem: 'IAM Platform', evidenceType: 'Review Log', timestamp: '2026-05-20T10:05:00Z', verificationStatus: 'Verified', confidence: 0.72, requirementId: '002-REQ2', summary: 'Least privilege review completed for 92% of accounts.', freshnessdays: 26, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00006', sourceSystem: 'Endpoint Portal', evidenceType: 'Policy Exception', timestamp: '2026-04-02T14:40:00Z', verificationStatus: 'Gap', confidence: 0.51, requirementId: '002-REQ3', summary: 'Two privileged accounts used for non-business activity.', freshnessdays: 74, freshnessBand: 'Warning' },
  { evidenceId: 'EVD00007', sourceSystem: 'SIEM', evidenceType: 'Audit Log', timestamp: '2026-06-13T16:50:00Z', verificationStatus: 'Verified', confidence: 0.95, requirementId: '003-REQ1', summary: 'All access events captured and retained.', freshnessdays: 2, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00008', sourceSystem: 'Log Archive', evidenceType: 'Retention Report', timestamp: '2026-05-30T12:30:00Z', verificationStatus: 'Pending', confidence: 0.64, requirementId: '003-REQ2', summary: 'Retention period nearing threshold for 12 log sources.', freshnessdays: 16, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00009', sourceSystem: 'Log Management', evidenceType: 'Access Review', timestamp: '2026-04-12T12:00:00Z', verificationStatus: 'Gap', confidence: 0.49, requirementId: '003-REQ3', summary: 'Monitoring of log access is not consistently enforced.', freshnessdays: 64, freshnessBand: 'Warning' },
  { evidenceId: 'EVD00010', sourceSystem: 'Vulnerability Scanner', evidenceType: 'Finding Summary', timestamp: '2026-06-09T10:00:00Z', verificationStatus: 'Verified', confidence: 0.91, requirementId: '004-REQ1', summary: 'Critical vulnerabilities remediated within the target window.', freshnessdays: 6, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00011', sourceSystem: 'CMDB', evidenceType: 'Inventory Export', timestamp: '2026-06-01T15:10:00Z', verificationStatus: 'Verified', confidence: 0.88, requirementId: '004-REQ2', summary: 'Asset inventory reviewed during monthly control execution.', freshnessdays: 14, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00012', sourceSystem: 'Records Portal', evidenceType: 'Retention Snapshot', timestamp: '2026-05-28T09:25:00Z', verificationStatus: 'Pending', confidence: 0.67, requirementId: '005-REQ1', summary: 'Deletion workflows require approval automation.', freshnessdays: 18, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00013', sourceSystem: 'Legal Hold System', evidenceType: 'Approval Log', timestamp: '2026-06-08T09:25:00Z', verificationStatus: 'Verified', confidence: 0.84, requirementId: '005-REQ2', summary: 'Legal hold requests documented and approved.', freshnessdays: 7, freshnessBand: 'Fresh' },
  { evidenceId: 'EVD00014', sourceSystem: 'Backup Console', evidenceType: 'Test Report', timestamp: '2026-06-03T17:10:00Z', verificationStatus: 'Verified', confidence: 0.92, requirementId: '006-REQ1', summary: 'Backup restore tests completed successfully.', freshnessdays: 12, freshnessBand: 'Fresh' },
];

export const dashboardMetrics: DashboardMetrics = {
  totalRequirements: requirements.length,
  compliantRequirements: requirements.filter((item) => item.status === 'Compliant').length,
  nonCompliantRequirements: requirements.filter((item) => item.status === 'Non-Compliant').length,
  partialRequirements: requirements.filter((item) => item.status === 'Partial').length,
  compliancePercentage: Math.round((requirements.filter((item) => item.status === 'Compliant').length / requirements.length) * 100),
  requirementCoverage: 92,
  avgConfidence: 0.79,
  evidenceFreshness: 88,
};

export const dashboardChartData: DashboardChartData = {
  statusDistribution: [
    { name: 'Compliant', value: requirements.filter((item) => item.status === 'Compliant').length, color: '#22c55e' },
    { name: 'Partial', value: requirements.filter((item) => item.status === 'Partial').length, color: '#f59e0b' },
    { name: 'Non-Compliant', value: requirements.filter((item) => item.status === 'Non-Compliant').length, color: '#ef4444' },
  ],
  frameworkCoverage: [
    { name: 'GDPR', coverage: 86 },
    { name: 'NIST', coverage: 91 },
    { name: 'PCI-DSS', coverage: 78 },
    { name: 'ISO27001', coverage: 82 },
    { name: 'SOX', coverage: 75 },
  ],
  trend: [
    { month: 'Jan', compliance: 62 },
    { month: 'Feb', compliance: 66 },
    { month: 'Mar', compliance: 71 },
    { month: 'Apr', compliance: 76 },
    { month: 'May', compliance: 81 },
    { month: 'Jun', compliance: 84 },
  ],
};

export const riskItems: RiskItem[] = [
  { title: 'Missing Evidence', description: 'Requirements without mapped evidence artifacts.', count: 3, severity: 'Critical' },
  { title: 'Stale Evidence', description: 'Evidence older than the freshness threshold.', count: 2, severity: 'High' },
  { title: 'Low Confidence Evidence', description: 'Mapped evidence with cosine similarity below 0.60.', count: 4, severity: 'Medium' },
  { title: 'Rejected Evidence', description: 'Evidence marked as rejected during review.', count: 2, severity: 'Low' },
];

export const frameworkCoverage: FrameworkCoverageRecord[] = [
  { name: 'GDPR', coverage: 86, requirementsCount: 4, compliantCount: 3, nonCompliantCount: 1, mappedRequirements: ['001-REQ1', '001-REQ3', '003-REQ1', '005-REQ1'] },
  { name: 'NIST', coverage: 91, requirementsCount: 8, compliantCount: 6, nonCompliantCount: 2, mappedRequirements: ['001-REQ1', '001-REQ2', '001-REQ3', '002-REQ1', '002-REQ2', '003-REQ1', '004-REQ1', '006-REQ1'] },
  { name: 'SOX', coverage: 75, requirementsCount: 6, compliantCount: 4, nonCompliantCount: 2, mappedRequirements: ['002-REQ1', '002-REQ2', '002-REQ3', '003-REQ1', '005-REQ1', '005-REQ2'] },
  { name: 'PCI-DSS', coverage: 78, requirementsCount: 2, compliantCount: 1, nonCompliantCount: 1, mappedRequirements: ['001-REQ1', '003-REQ2'] },
  { name: 'ISO27001', coverage: 82, requirementsCount: 5, compliantCount: 4, nonCompliantCount: 1, mappedRequirements: ['001-REQ2', '002-REQ2', '004-REQ1', '004-REQ2', '006-REQ1'] },
];

export const reportData: ReportData = {
  executiveSummary: {
    compliancePercentage: dashboardMetrics.compliancePercentage,
    requirementCoverage: 92,
    evidenceFreshness: 88,
  },
  requirements,
};

export function getRequirementDetail(id: string): RequirementDetail | undefined {
  const base = requirements.find((item) => item.id === id);
  if (!base) {
    return undefined;
  }

  const matchingEvidence = evidence.filter((item) => item.requirementId === id);
  return {
    ...base,
    narrative: `${base.policyName} is ${base.status.toLowerCase()} against the mapped evidence set. The control is supported by ${matchingEvidence.length} evidence item(s) with an average confidence of ${Math.round(matchingEvidence.reduce((s, e) => s + e.confidence, 0) / Math.max(matchingEvidence.length, 1) * 100)}%. Continued audit monitoring is required.`,
    evidenceIds: matchingEvidence.map((item) => item.evidenceId),
    matchedEvidence: matchingEvidence.map((ev) => ({
      evidenceId: ev.evidenceId,
      similarity: ev.confidence,
      sourceSystem: ev.sourceSystem,
      evidenceType: ev.evidenceType,
      timestamp: ev.timestamp,
      verificationStatus: ev.verificationStatus,
      confidence: ev.confidence,
      summary: ev.summary,
      freshnessdays: ev.freshnessdays,
      freshnessBand: ev.freshnessBand,
    })),
    timeline: requirementTimeline(id, base.policyName),
  };
}
