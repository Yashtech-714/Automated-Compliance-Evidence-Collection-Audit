import { useMemo, useState } from 'react';

import { FrameworkCard } from '../components/FrameworkCard';
import { PageSkeleton } from '../components/LoadingSkeletons';
import { Badge, Card, CardContent, CardHeader, CardTitle } from '../components/ui';
import { useAsyncData } from '../hooks/useAsyncData';
import { getFrameworkCoverage } from '../services/frameworkService';
import { getRequirements } from '../services/requirementsService';
import type { FrameworkCoverageRecord } from '../types';

export function FrameworksPage() {
  const { data, loading } = useAsyncData(getFrameworkCoverage, []);
  const { data: requirements } = useAsyncData(getRequirements, []);
  const [selectedFramework, setSelectedFramework] = useState<string>('GDPR');

  const selected = useMemo(() => data?.find((item) => item.name === selectedFramework) ?? data?.[0], [data, selectedFramework]);
  const mappedRequirements = useMemo(
    () => (requirements ?? []).filter((item) => item.frameworks.includes(selected?.name ?? '')),
    [requirements, selected],
  );

  if (loading || !data) {
    return <PageSkeleton />;
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm uppercase tracking-[0.3em] text-primary">Framework coverage</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">Coverage by framework</h1>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        {data.map((framework) => (
          <FrameworkCard
            key={framework.name}
            framework={framework}
            onClick={() => setSelectedFramework(framework.name)}
          />
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Mapped requirements for {selected?.name}</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex flex-wrap gap-2">
            {selected?.mappedRequirements.map((req) => (
              <Badge key={req} variant="outline">{req}</Badge>
            ))}
          </div>
          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
            {mappedRequirements.map((item) => (
              <div key={item.id} className="rounded-2xl border border-border p-4">
                <p className="text-sm font-semibold">{item.id}</p>
                <p className="mt-1 text-sm text-muted-foreground">{item.requirementText}</p>
                <div className="mt-3 flex items-center justify-between text-xs text-muted-foreground">
                  <span>{item.policyName}</span>
                  <span>{item.status}</span>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
