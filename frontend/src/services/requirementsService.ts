import { delay, hasBackend, apiClient } from './api';
import { getRequirementDetail, requirements } from '../utils/mockData';
import type { RequirementDetail, RequirementRecord } from '../types';

export async function getRequirements(): Promise<RequirementRecord[]> {
  if (hasBackend) {
    const response = await apiClient.get('/requirements');
    return response.data.data ?? response.data;
  }

  return delay(requirements);
}

export async function getRequirementById(id: string): Promise<RequirementDetail | undefined> {
  if (hasBackend) {
    const response = await apiClient.get(`/requirements/${id}`);
    return response.data.data ?? response.data;
  }

  return delay(getRequirementDetail(id));
}
