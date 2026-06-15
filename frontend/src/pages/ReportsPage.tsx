import { useAsyncData } from '../hooks/useAsyncData';
import { getReport, exportReportJson, exportReportPdf } from '../services/reportService';
import { PageSkeleton } from '../components/LoadingSkeletons';
import { Badge, Button, Card, CardContent, CardHeader, CardTitle, Table, TableCell, TableHead, TableRow } from '../components/ui';
import { formatConfidence, formatPercentage } from '../utils/format';

export function ReportsPage() {
  const { data, loading } = useAsyncData(getReport, []);

  if (loading || !data) {
    return <PageSkeleton />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-primary">Audit reports</p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight">Executive report</h1>
        </div>
        <div className="flex gap-3">
          <Button variant="outline" onClick={() => exportReportJson(data)}>Export JSON</Button>
          <Button onClick={() => exportReportPdf(data)}>Export PDF</Button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card><CardHeader><CardTitle>Compliance percentage</CardTitle></CardHeader><CardContent><p className="text-3xl font-semibold">{formatPercentage(data.executiveSummary.compliancePercentage)}</p></CardContent></Card>
        <Card><CardHeader><CardTitle>Requirement coverage</CardTitle></CardHeader><CardContent><p className="text-3xl font-semibold">{formatPercentage(data.executiveSummary.requirementCoverage)}</p></CardContent></Card>
        <Card><CardHeader><CardTitle>Evidence freshness</CardTitle></CardHeader><CardContent><p className="text-3xl font-semibold">{formatPercentage(data.executiveSummary.evidenceFreshness)}</p></CardContent></Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Requirements report</CardTitle>
        </CardHeader>
        <CardContent className="overflow-hidden rounded-2xl border border-border p-0">
          <Table>
            <thead className="bg-muted/30">
              <tr>
                <TableHead>Requirement</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Evidence Count</TableHead>
                <TableHead>Confidence</TableHead>
              </tr>
            </thead>
            <tbody>
              {data.requirements.map((item) => (
                <TableRow key={item.id}>
                  <TableCell className="font-medium">{item.id}</TableCell>
                  <TableCell>
                    <Badge variant={item.status === 'Compliant' ? 'success' : item.status === 'Partial' ? 'warning' : 'danger'}>{item.status}</Badge>
                  </TableCell>
                  <TableCell>{item.evidenceCount}</TableCell>
                  <TableCell>{formatConfidence(item.confidence)}</TableCell>
                </TableRow>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}
