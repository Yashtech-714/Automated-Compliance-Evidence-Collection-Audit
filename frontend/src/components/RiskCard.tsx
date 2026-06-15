import { AlertTriangle } from 'lucide-react';

import type { RiskItem } from '../types';
import { Badge, Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui';
import { StatusBadge } from './StatusBadge';

export function RiskCard({ item }: { item: RiskItem }) {
  return (
    <Card className="border-border/70 bg-card/90">
      <CardHeader className="flex flex-row items-start justify-between gap-4">
        <div>
          <CardTitle className="flex items-center gap-2 text-base">
            <AlertTriangle className="h-4 w-4 text-amber-400" />
            {item.title}
          </CardTitle>
          <CardDescription>{item.description}</CardDescription>
        </div>
        <div className="flex flex-col items-end gap-2">
          <Badge variant={item.severity === 'Critical' ? 'danger' : item.severity === 'High' ? 'warning' : 'neutral'}>{item.severity}</Badge>
          <span className="text-2xl font-semibold">{item.count}</span>
        </div>
      </CardHeader>
      <CardContent className="pt-0">
        <StatusBadge status={item.severity} />
      </CardContent>
    </Card>
  );
}
