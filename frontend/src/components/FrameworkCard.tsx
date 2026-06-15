import { Progress } from './Progress';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui';
import type { FrameworkCoverageRecord } from '../types';
import { formatPercentage } from '../utils/format';

export function FrameworkCard({ framework, onClick }: { framework: FrameworkCoverageRecord; onClick?: () => void }) {
  return (
    <Card className="cursor-pointer transition-transform hover:-translate-y-1 hover:shadow-glow" onClick={onClick}>
      <CardHeader>
        <CardTitle className="flex items-center justify-between text-base">
          {framework.name}
          <span className="text-2xl font-semibold text-primary">{formatPercentage(framework.coverage)}</span>
        </CardTitle>
        <CardDescription>{framework.requirementsCount} mapped requirements</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <Progress value={framework.coverage} />
        <div className="grid grid-cols-2 gap-3 text-sm text-muted-foreground sm:grid-cols-4">
          <div>
            <p className="font-medium text-foreground">{framework.requirementsCount}</p>
            <p>Requirements</p>
          </div>
          <div>
            <p className="font-medium text-emerald-400">{framework.compliantCount}</p>
            <p>Compliant</p>
          </div>
          <div>
            <p className="font-medium text-rose-400">{framework.nonCompliantCount}</p>
            <p>Non-compliant</p>
          </div>
          <div>
            <p className="font-medium text-sky-400">{formatPercentage(framework.coverage)}</p>
            <p>Coverage</p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
