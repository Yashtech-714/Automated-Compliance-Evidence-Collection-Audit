import { delay, hasBackend, apiClient } from './api';
import type { GapItem } from '../types';

const mockGaps: GapItem[] = [
  { category: 'missing_evidence', title: 'Missing evidence', requirementId: '002-REQ3', policyName: 'Access Control and Identity Management', severity: 'Critical', recommendation: 'Attach validated evidence or remediate the control gap immediately.' },
  { category: 'stale_evidence', title: 'Stale evidence', requirementId: '003-REQ2', evidenceId: 'EVD00008', policyName: 'Audit Logging and Monitoring', severity: 'High', recommendation: 'Evidence is 46 days old. Refresh log retention reports and re-verify.' },
  { category: 'low_confidence', title: 'Low confidence evidence', requirementId: '005-REQ1', evidenceId: 'EVD00012', policyName: 'Data Retention and Disposal', severity: 'Medium', recommendation: 'Collect stronger evidence with clearer audit trail support.' },
  { category: 'rejected_evidence', title: 'Rejected evidence', requirementId: '003-REQ3', evidenceId: 'EVD00009', policyName: 'Audit Logging and Monitoring', severity: 'Low', recommendation: 'Replace rejected artifacts with approved control evidence.' },
];

export async function getGaps(): Promise<GapItem[]> {
  if (hasBackend) {
    const response = await apiClient.get('/gaps');
    return response.data.data ?? response.data;
  }
  return delay(mockGaps);
}

export async function getGapSummary(): Promise<Record<string, { count: number; label: string; items: GapItem[] }>> {
  if (hasBackend) {
    const response = await apiClient.get('/gaps/summary');
    return response.data.data ?? response.data;
  }
  const cats = ['missing_evidence', 'stale_evidence', 'low_confidence', 'rejected_evidence'] as const;
  const labels: Record<string, string> = {
    missing_evidence: 'Missing Evidence',
    stale_evidence: 'Stale Evidence',
    low_confidence: 'Low Confidence',
    rejected_evidence: 'Rejected Evidence',
  };
  return delay(Object.fromEntries(cats.map((c) => [c, { count: mockGaps.filter((g) => g.category === c).length, label: labels[c], items: mockGaps.filter((g) => g.category === c) }])));
}
