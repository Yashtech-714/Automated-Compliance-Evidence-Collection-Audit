import { useMemo } from 'react';
import { ShieldCheck, AlertTriangle, FileCheck2, FileX2 } from 'lucide-react';

import { BarChartCard } from '../components/BarChartCard';
import { LineChartCard } from '../components/LineChartCard';
import { PageSkeleton } from '../components/LoadingSkeletons';
import { PieChartCard } from '../components/PieChartCard';
import { RiskCard } from '../components/RiskCard';
import { SummaryCard } from '../components/SummaryCard';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui';
import { useAsyncData } from '../hooks/useAsyncData';
import { getDashboardCharts, getDashboardMetrics, getRiskItems } from '../services/dashboardService';
import type { DashboardChartData, DashboardMetrics, RiskItem } from '../types';
import { formatPercentage } from '../utils/format';

interface DashboardBundle {
  metrics: DashboardMetrics;
  charts: DashboardChartData;
  risks: RiskItem[];
}

export function DashboardPage() {
  const { data, loading } = useAsyncData<DashboardBundle>(
    async () => {
      const [metrics, charts, risksRaw] = await Promise.all([getDashboardMetrics(), getDashboardCharts(), getRiskItems()]);
      const risks = Array.isArray(risksRaw) ? risksRaw : [];
      return { metrics, charts, risks };
    },
    [],
  );

  const summaryCards = useMemo(
    () => [
      { title: 'Total Requirements', value: data?.metrics.totalRequirements ?? 0, description: 'All mapped policy obligations', accent: 'blue' as const, icon: FileCheck2 },
      { title: 'Compliant Requirements', value: data?.metrics.compliantRequirements ?? 0, description: 'Controls meeting policy requirements', accent: 'green' as const, icon: ShieldCheck },
      { title: 'Non-Compliant Requirements', value: data?.metrics.nonCompliantRequirements ?? 0, description: 'Requirements requiring remediation', accent: 'red' as const, icon: FileX2 },
      { title: 'Compliance Percentage', value: formatPercentage(data?.metrics.compliancePercentage ?? 0), description: 'Overall compliance posture', accent: 'yellow' as const, icon: AlertTriangle },
    ],
    [data],
  );

  if (loading || !data) {
    return <PageSkeleton />;
  }

  return (
    <div className="space-y-8">
      <div>
        <p className="text-sm uppercase tracking-[0.3em] text-primary">Compliance dashboard</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">Executive overview</h1>
        <p className="mt-2 max-w-3xl text-sm text-muted-foreground">Monitor evidence quality, framework coverage, and compliance trends across the organization.</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {summaryCards.map((item) => {
          const Icon = item.icon;
          return <SummaryCard key={item.title} title={item.title} value={`${item.value}`} description={item.description} accent={item.accent} />;
        })}
      </div>

      <div className="grid gap-6 xl:grid-cols-3">
        <PieChartCard data={data.charts.statusDistribution} />
        <BarChartCard data={data.charts.frameworkCoverage} />
        <LineChartCard data={data.charts.trend} />
      </div>

      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold">Risk signals</h2>
          <span className="text-sm text-muted-foreground">Green = Compliant • Yellow = Partial • Red = Non-compliant</span>
        </div>
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {data.risks.map((item) => (
            <RiskCard key={item.title} item={item} />
          ))}
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Executive snapshot</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-4 md:grid-cols-4">
          <div>
            <p className="text-sm text-muted-foreground">Compliance posture</p>
            <p className="mt-1 text-2xl font-semibold">{formatPercentage(data.metrics.compliancePercentage)}</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground">Evidence freshness</p>
            <p className="mt-1 text-2xl font-semibold text-emerald-400">{formatPercentage(data.metrics.evidenceFreshness ?? 88)}</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground">Requirement coverage</p>
            <p className="mt-1 text-2xl font-semibold text-sky-400">{formatPercentage(data.metrics.requirementCoverage ?? 92)}</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground">Avg confidence</p>
            <p className="mt-1 text-2xl font-semibold text-violet-400">{formatPercentage(Math.round((data.metrics.avgConfidence ?? 0.79) * 100))}</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
