import { useParams } from 'react-router-dom';
import { ShieldCheck, Clock, AlertTriangle, Activity } from 'lucide-react';

import { EvidenceCard } from '../components/EvidenceCard';
import { PageSkeleton } from '../components/LoadingSkeletons';
import { TimelineCard } from '../components/TimelineCard';
import { Badge, Card, CardContent, CardHeader, CardTitle } from '../components/ui';
import { useAsyncData } from '../hooks/useAsyncData';
import { getRequirementById } from '../services/requirementsService';
import { formatConfidence, formatPercentage } from '../utils/format';
import type { FreshnessBand, MatchedEvidence } from '../types';

function FreshnessBadge({ band, days }: { band: FreshnessBand; days: number | null }) {
  const variantMap: Record<FreshnessBand, 'success' | 'warning' | 'danger' | 'neutral'> = {
    Fresh: 'success',
    Warning: 'warning',
    Stale: 'danger',
    Unknown: 'neutral',
  };
  return (
    <Badge variant={variantMap[band] ?? 'neutral'}>
      {band}{days != null ? ` · ${days}d` : ''}
    </Badge>
  );
}

function MatchedEvidenceCard({ item, rank }: { item: MatchedEvidence; rank: number }) {
  const simPct = Math.round(item.similarity * 100);
  const simColor = simPct >= 80 ? 'text-emerald-400' : simPct >= 60 ? 'text-amber-400' : 'text-red-400';
  return (
    <Card>
      <CardHeader className="pb-2">
        <div className="flex items-start justify-between gap-2">
          <div>
            <p className="text-xs uppercase tracking-widest text-muted-foreground">#{rank} · {item.evidenceId}</p>
            <CardTitle className="mt-1 text-sm">{item.evidenceType}</CardTitle>
          </div>
          <div className="text-right">
            <p className={`text-lg font-bold ${simColor}`}>{formatConfidence(item.similarity)}</p>
            <p className="text-xs text-muted-foreground">similarity</p>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-2 text-sm">
        <p className="text-muted-foreground leading-relaxed">{item.summary}</p>
        <div className="flex flex-wrap gap-2 pt-1">
          <Badge variant="outline">{item.sourceSystem}</Badge>
          <Badge variant={item.verificationStatus === 'Approved' || item.verificationStatus === 'Verified' ? 'success' : item.verificationStatus === 'Gap' ? 'danger' : 'warning'}>
            {item.verificationStatus}
          </Badge>
          {item.freshnessBand && <FreshnessBadge band={item.freshnessBand} days={item.freshnessdays} />}
        </div>
        <p className="text-xs text-muted-foreground">Collected: {item.timestamp ? item.timestamp.slice(0, 10) : '—'}</p>
      </CardContent>
    </Card>
  );
}

export function RequirementDetailPage() {
  const { id } = useParams();
  const { data: requirement, loading } = useAsyncData(() => getRequirementById(id ?? ''), [id]);

  if (loading || !requirement) {
    return <PageSkeleton />;
  }

  const matchedEvidence = (requirement as any).matchedEvidence ?? [];
  const overallConfidence = matchedEvidence.length
    ? matchedEvidence.reduce((sum: number, e: MatchedEvidence) => sum + e.similarity, 0) / matchedEvidence.length
    : requirement.confidence;

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm uppercase tracking-[0.3em] text-primary">Requirement details</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">{requirement.id}</h1>
        <p className="mt-2 text-muted-foreground">{requirement.policyName}</p>
      </div>

      <div className="grid gap-6 xl:grid-cols-3">
        {/* Requirement info */}
        <Card className="xl:col-span-2">
          <CardHeader>
            <CardTitle>Requirement information</CardTitle>
          </CardHeader>
          <CardContent className="grid gap-4 md:grid-cols-2">
            <div><p className="text-xs uppercase text-muted-foreground">Requirement ID</p><p>{requirement.id}</p></div>
            <div><p className="text-xs uppercase text-muted-foreground">Policy</p><p>{requirement.policyName}</p></div>
            <div><p className="text-xs uppercase text-muted-foreground">Scope</p><p>{requirement.scope}</p></div>
            <div><p className="text-xs uppercase text-muted-foreground">Audit Frequency</p><p>{requirement.auditFrequency}</p></div>
            <div className="md:col-span-2">
              <p className="text-xs uppercase text-muted-foreground">Requirement text</p>
              <p className="mt-1 text-sm leading-relaxed">{requirement.requirementText}</p>
            </div>
            <div className="md:col-span-2">
              <p className="text-xs uppercase text-muted-foreground">Framework mappings</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {requirement.frameworks.map((framework) => (
                  <Badge key={framework} variant="outline">{framework}</Badge>
                ))}
              </div>
            </div>
            <div>
              <p className="text-xs uppercase text-muted-foreground">Status</p>
              <Badge variant={requirement.status === 'Compliant' ? 'success' : requirement.status === 'Partial' ? 'warning' : 'danger'}>{requirement.status}</Badge>
            </div>
            <div>
              <p className="text-xs uppercase text-muted-foreground">Overall confidence (top-K avg)</p>
              <p>{formatConfidence(overallConfidence)}</p>
            </div>
          </CardContent>
        </Card>

        {/* Narrative */}
        <Card>
          <CardHeader>
            <CardTitle>Auditor narrative</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm leading-7 text-muted-foreground">{requirement.narrative}</p>
          </CardContent>
        </Card>
      </div>

      {/* Aggregate confidence stats */}
      {matchedEvidence.length > 0 && (
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardContent className="pt-5 flex items-center gap-3">
              <Activity className="h-5 w-5 text-sky-400" />
              <div>
                <p className="text-xs text-muted-foreground">Top-K evidence</p>
                <p className="text-xl font-bold">{matchedEvidence.length}</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-5 flex items-center gap-3">
              <ShieldCheck className="h-5 w-5 text-emerald-400" />
              <div>
                <p className="text-xs text-muted-foreground">Avg similarity</p>
                <p className="text-xl font-bold">{formatConfidence(overallConfidence)}</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-5 flex items-center gap-3">
              <ShieldCheck className="h-5 w-5 text-violet-400" />
              <div>
                <p className="text-xs text-muted-foreground">Best match</p>
                <p className="text-xl font-bold">{formatConfidence(matchedEvidence[0]?.similarity ?? 0)}</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-5 flex items-center gap-3">
              <Clock className="h-5 w-5 text-amber-400" />
              <div>
                <p className="text-xs text-muted-foreground">Fresh evidence</p>
                <p className="text-xl font-bold">{matchedEvidence.filter((e: MatchedEvidence) => e.freshnessBand === 'Fresh').length}/{matchedEvidence.length}</p>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Top-K matched evidence */}
      <section className="space-y-4">
        <h2 className="text-xl font-semibold">Top-K matched evidence <span className="text-sm font-normal text-muted-foreground">(weighted average confidence)</span></h2>
        {matchedEvidence.length > 0 ? (
          <div className="grid gap-4 lg:grid-cols-2 xl:grid-cols-3">
            {matchedEvidence.map((item: MatchedEvidence, idx: number) => (
              <MatchedEvidenceCard key={item.evidenceId} item={item} rank={idx + 1} />
            ))}
          </div>
        ) : (
          <Card>
            <CardContent className="py-8 text-center text-muted-foreground">
              <AlertTriangle className="mx-auto mb-2 h-6 w-6 text-amber-400" />
              <p>No evidence matched for this requirement.</p>
            </CardContent>
          </Card>
        )}
      </section>

      {/* Timeline */}
      <div className="grid gap-6 xl:grid-cols-2">
        <TimelineCard events={requirement.timeline} />
        <Card>
          <CardHeader>
            <CardTitle>Evidence IDs</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-3 text-sm text-muted-foreground">
              {requirement.evidenceIds.map((evidenceId) => (
                <li key={evidenceId} className="flex items-center justify-between rounded-xl border border-border px-4 py-3">
                  <span>{evidenceId}</span>
                  <Badge variant="outline">Mapped</Badge>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
