import { dashboardChartData, dashboardMetrics, riskItems } from '../utils/mockData';
import { delay, hasBackend, apiClient } from './api';
import type { DashboardChartData, DashboardMetrics, RiskItem } from '../types';

export async function getDashboardMetrics(): Promise<DashboardMetrics> {
  if (hasBackend) {
    try {
      const response = await apiClient.get('/dashboard/metrics');
      return response.data?.data ?? response.data;
    } catch {
      return dashboardMetrics;
    }
  }
  return delay(dashboardMetrics);
}

export async function getDashboardCharts(): Promise<DashboardChartData> {
  if (hasBackend) {
    try {
      const response = await apiClient.get('/dashboard/charts');
      return response.data?.data ?? response.data;
    } catch {
      return dashboardChartData;
    }
  }
  return delay(dashboardChartData);
}

export async function getRiskItems(): Promise<RiskItem[]> {
  if (hasBackend) {
    try {
      const response = await apiClient.get('/dashboard/risks');
      const raw = response.data?.data ?? response.data;
      return Array.isArray(raw) ? raw : riskItems;
    } catch {
      return riskItems;
    }
  }
  return delay(riskItems);
}
