import { delay, hasBackend, apiClient } from './api';
import { frameworkCoverage } from '../utils/mockData';
import type { FrameworkCoverageRecord } from '../types';

export async function getFrameworkCoverage(): Promise<FrameworkCoverageRecord[]> {
  if (hasBackend) {
    const response = await apiClient.get('/frameworks');
    return response.data.data ?? response.data;
  }

  return delay(frameworkCoverage);
}
