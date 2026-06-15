import { ArrowUpRight } from 'lucide-react';

import { Card, CardContent } from './ui';

interface Props {
  title: string;
  value: string;
  description: string;
  accent?: 'green' | 'yellow' | 'red' | 'blue';
}

const accentClasses: Record<NonNullable<Props['accent']>, string> = {
  green: 'from-emerald-500/20 to-emerald-500/0 border-emerald-500/20',
  yellow: 'from-amber-500/20 to-amber-500/0 border-amber-500/20',
  red: 'from-rose-500/20 to-rose-500/0 border-rose-500/20',
  blue: 'from-sky-500/20 to-sky-500/0 border-sky-500/20',
};

export function SummaryCard({ title, value, description, accent = 'blue' }: Props) {
  return (
    <Card className={`bg-gradient-to-br ${accentClasses[accent]} shadow-sm`}>
      <CardContent className="p-6">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-sm font-medium text-muted-foreground">{title}</p>
            <p className="mt-2 text-3xl font-semibold tracking-tight">{value}</p>
            <p className="mt-2 text-sm text-muted-foreground">{description}</p>
          </div>
          <div className="rounded-2xl bg-background/70 p-3 text-primary shadow-sm backdrop-blur">
            <ArrowUpRight className="h-5 w-5" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
