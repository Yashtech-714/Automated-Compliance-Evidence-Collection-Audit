import { AlertCircle, AlertOctagon, Clock3, FileX2 } from 'lucide-react';

import { Badge, Card, CardContent, CardHeader, CardTitle } from '../components/ui';
import { PageSkeleton } from '../components/LoadingSkeletons';
import { useAsyncData } from '../hooks/useAsyncData';
import { getGaps } from '../services/gapService';
import type { GapItem, GapCategory } from '../types';

const categoryMeta: Record<GapCategory, { icon: typeof FileX2; color: string }> = {
  missing_evidence: { icon: FileX2, color: 'text-rose-400' },
  stale_evidence: { icon: Clock3, color: 'text-amber-400' },
  low_confidence: { icon: AlertCircle, color: 'text-orange-400' },
  rejected_evidence: { icon: AlertOctagon, color: 'text-red-400' },
};

const categoryLabels: Record<GapCategory, string> = {
  missing_evidence: 'Missing evidence',
  stale_evidence: 'Stale evidence',
  low_confidence: 'Low confidence evidence',
  rejected_evidence: 'Rejected evidence',
};

function GapCard({ item }: { item: GapItem }) {
  const meta = categoryMeta[item.category] ?? { icon: FileX2, color: 'text-rose-400' };
  const Icon = meta.icon;
  return (
    <Card>
      <CardHeader className="flex flex-row items-start justify-between gap-4">
        <div>
          <CardTitle className="flex items-center gap-2 text-base">
            <Icon className={`h-4 w-4 ${meta.color}`} />
            {categoryLabels[item.category] ?? item.title}
          </CardTitle>
          <p className="mt-1 text-sm text-muted-foreground">
            Requirement: <span className="font-medium text-foreground">{item.requirementId}</span>
            {item.evidenceId && (
              <> · Evidence: <span className="font-medium text-foreground">{item.evidenceId}</span></>
            )}
          </p>
          <p className="text-xs text-muted-foreground">{item.policyName}</p>
        </div>
        <Badge variant={item.severity === 'Critical' ? 'danger' : item.severity === 'High' ? 'warning' : 'neutral'}>
          {item.severity}
        </Badge>
      </CardHeader>
      <CardContent>
        <p className="text-sm text-muted-foreground">{item.recommendation}</p>
      </CardContent>
    </Card>
  );
}

export function GapAnalysisPage() {
  const { data: gaps, loading } = useAsyncData(getGaps, []);

  if (loading || !gaps) {
    return <PageSkeleton />;
  }

  const categories: GapCategory[] = ['missing_evidence', 'stale_evidence', 'low_confidence', 'rejected_evidence'];
  const severityLabels: Record<GapCategory, string> = {
    missing_evidence: 'Critical',
    stale_evidence: 'High',
    low_confidence: 'Medium',
    rejected_evidence: 'Low',
  };

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm uppercase tracking-[0.3em] text-primary">Gap analysis</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">Evidence and control gaps</h1>
        <p className="mt-2 text-sm text-muted-foreground">
          {gaps.length} total gaps identified across {new Set(gaps.map((g) => g.requirementId)).size} requirements.
        </p>
      </div>

      {/* Summary cards */}
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {categories.map((cat) => {
          const count = gaps.filter((g) => g.category === cat).length;
          const meta = categoryMeta[cat];
          const Icon = meta.icon;
          return (
            <Card key={cat}>
              <CardContent className="flex items-center gap-4 pt-6">
                <div className={`rounded-xl bg-muted/30 p-3`}>
                  <Icon className={`h-5 w-5 ${meta.color}`} />
                </div>
                <div>
                  <p className="text-2xl font-bold">{count}</p>
                  <p className="text-xs text-muted-foreground">{categoryLabels[cat]}</p>
                  <Badge className="mt-1" variant={severityLabels[cat] === 'Critical' ? 'danger' : severityLabels[cat] === 'High' ? 'warning' : 'neutral'}>
                    {severityLabels[cat]}
                  </Badge>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Gap list grouped by category */}
      {categories.map((cat) => {
        const catGaps = gaps.filter((g) => g.category === cat);
        if (catGaps.length === 0) return null;
        return (
          <section key={cat} className="space-y-3">
            <h2 className="text-lg font-semibold">{categoryLabels[cat]} <span className="text-sm font-normal text-muted-foreground">({catGaps.length})</span></h2>
            <div className="grid gap-4 xl:grid-cols-2">
              {catGaps.slice(0, 10).map((item, idx) => (
                <GapCard key={`${item.requirementId}-${item.evidenceId ?? idx}`} item={item} />
              ))}
            </div>
          </section>
        );
      })}
    </div>
  );
}
