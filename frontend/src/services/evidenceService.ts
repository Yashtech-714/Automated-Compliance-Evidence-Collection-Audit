import { delay, hasBackend, apiClient } from './api';
import { evidence } from '../utils/mockData';
import type { EvidenceRecord } from '../types';

export async function getEvidence(): Promise<EvidenceRecord[]> {
  if (hasBackend) {
    const response = await apiClient.get('/evidence');
    return response.data.data ?? response.data;
  }

  return delay(evidence);
}

export async function getEvidenceById(evidenceId: string): Promise<EvidenceRecord | undefined> {
  const records = await getEvidence();
  return records.find((item) => item.evidenceId === evidenceId);
}
