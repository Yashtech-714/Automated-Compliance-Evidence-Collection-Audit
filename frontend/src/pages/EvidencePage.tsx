import { useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';

import { EvidenceDetailsModal } from '../components/EvidenceDetailsModal';
import { PageSkeleton } from '../components/LoadingSkeletons';
import { Badge, Card, CardContent, CardHeader, CardTitle, Input, Select, Table, TableCell, TableHead, TableRow } from '../components/ui';
import { useAsyncData } from '../hooks/useAsyncData';
import { getEvidence } from '../services/evidenceService';
import type { EvidenceRecord, FreshnessBand } from '../types';
import { formatConfidence, formatDate } from '../utils/format';

function FreshnessBadge({ band, days }: { band?: FreshnessBand; days?: number | null }) {
  const variant = band === 'Fresh' ? 'success' : band === 'Warning' ? 'warning' : band === 'Stale' ? 'danger' : 'neutral';
  return (
    <Badge variant={variant}>
      {band ?? 'Unknown'}{days != null ? ` · ${days}d` : ''}
    </Badge>
  );
}

export function EvidencePage() {
  const { data, loading } = useAsyncData(getEvidence, []);
  const [searchParams] = useSearchParams();
  const [search, setSearch] = useState(() => searchParams.get('q') ?? '');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [freshnessFilter, setFreshnessFilter] = useState<string>('all');
  const [selected, setSelected] = useState<EvidenceRecord | null>(null);

  const filtered = useMemo(() => {
    return (data ?? []).filter((item) => {
      const matchesSearch =
        item.evidenceId.toLowerCase().includes(search.toLowerCase()) ||
        item.sourceSystem.toLowerCase().includes(search.toLowerCase());
      const matchesStatus = statusFilter === 'all' || item.verificationStatus === statusFilter;
      const matchesFreshness = freshnessFilter === 'all' || item.freshnessBand === freshnessFilter;
      return matchesSearch && matchesStatus && matchesFreshness;
    });
  }, [data, search, statusFilter, freshnessFilter]);

  if (loading || !data) {
    return <PageSkeleton />;
  }

  const freshCount = data.filter((e) => e.freshnessBand === 'Fresh').length;
  const warnCount = data.filter((e) => e.freshnessBand === 'Warning').length;
  const staleCount = data.filter((e) => e.freshnessBand === 'Stale').length;

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm uppercase tracking-[0.3em] text-primary">Evidence explorer</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">Review evidence artifacts</h1>
        <p className="mt-2 text-sm text-muted-foreground">
          {data.length} records · <span className="text-emerald-400">{freshCount} fresh</span> · <span className="text-amber-400">{warnCount} warning</span> · <span className="text-red-400">{staleCount} stale</span>
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Evidence inventory</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 md:grid-cols-3">
            <Input placeholder="Search evidence ID or source" value={search} onChange={(e) => setSearch(e.target.value)} />
            <Select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
              <option value="all">All statuses</option>
              <option value="Approved">Approved</option>
              <option value="Verified">Verified</option>
              <option value="Pending">Pending</option>
              <option value="Needs_Review">Needs Review</option>
              <option value="Needs_Update">Needs Update</option>
              <option value="Gap">Gap</option>
            </Select>
            <Select value={freshnessFilter} onChange={(e) => setFreshnessFilter(e.target.value)}>
              <option value="all">All freshness</option>
              <option value="Fresh">🟢 Fresh (≤30 days)</option>
              <option value="Warning">🟡 Warning (31–90 days)</option>
              <option value="Stale">🔴 Stale (&gt;90 days)</option>
            </Select>
          </div>

          <div className="overflow-hidden rounded-2xl border border-border">
            <Table>
              <thead className="bg-muted/30">
                <tr>
                  <TableHead>Evidence ID</TableHead>
                  <TableHead>Source System</TableHead>
                  <TableHead>Evidence Type</TableHead>
                  <TableHead>Timestamp</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Freshness</TableHead>
                  <TableHead>Confidence</TableHead>
                </tr>
              </thead>
              <tbody>
                {filtered.map((item) => (
                  <TableRow key={item.evidenceId} className="cursor-pointer" onClick={() => setSelected(item)}>
                    <TableCell className="font-medium">{item.evidenceId}</TableCell>
                    <TableCell>{item.sourceSystem}</TableCell>
                    <TableCell>{item.evidenceType}</TableCell>
                    <TableCell>{formatDate(item.timestamp)}</TableCell>
                    <TableCell>
                      <Badge variant={
                        item.verificationStatus === 'Verified' || item.verificationStatus === 'Approved' ? 'success'
                          : item.verificationStatus === 'Pending' || item.verificationStatus === 'Needs_Review' ? 'warning'
                          : 'danger'
                      }>{item.verificationStatus}</Badge>
                    </TableCell>
                    <TableCell>
                      <FreshnessBadge band={item.freshnessBand} days={item.freshnessdays} />
                    </TableCell>
                    <TableCell>{formatConfidence(item.confidence)}</TableCell>
                  </TableRow>
                ))}
              </tbody>
            </Table>
          </div>
        </CardContent>
      </Card>

      <EvidenceDetailsModal evidence={selected} open={Boolean(selected)} onClose={() => setSelected(null)} />
    </div>
  );
}
