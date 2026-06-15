import { Card, CardContent, CardHeader, CardTitle } from './ui';
import { StatusBadge } from './StatusBadge';
import type { TimelineEvent } from '../types';
import { formatDate } from '../utils/format';

export function TimelineCard({ events }: { events: TimelineEvent[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Timeline</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {events.map((event) => (
            <div key={`${event.timestamp}-${event.label}`} className="flex gap-4">
              <div className="mt-1 h-3 w-3 rounded-full bg-primary" />
              <div className="flex-1 border-b border-border pb-4 last:border-0">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="font-medium">{event.label}</p>
                  <StatusBadge status={event.status} />
                </div>
                <p className="text-sm text-muted-foreground">{formatDate(event.timestamp)}</p>
                <p className="mt-1 text-sm text-muted-foreground">{event.detail}</p>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
