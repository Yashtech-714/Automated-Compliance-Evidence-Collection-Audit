import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui';
import { StatusBadge } from './StatusBadge';
import type { EvidenceRecord } from '../types';
import { formatConfidence, formatDate } from '../utils/format';

export function EvidenceCard({ evidence }: { evidence: EvidenceRecord }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">{evidence.evidenceId}</CardTitle>
        <CardDescription>{evidence.sourceSystem}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3 text-sm">
        <p className="text-muted-foreground">{evidence.summary}</p>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <p className="text-xs uppercase text-muted-foreground">Type</p>
            <p>{evidence.evidenceType}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-muted-foreground">Timestamp</p>
            <p>{formatDate(evidence.timestamp)}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-muted-foreground">Verification</p>
            <StatusBadge status={evidence.verificationStatus} />
          </div>
          <div>
            <p className="text-xs uppercase text-muted-foreground">Confidence</p>
            <p>{formatConfidence(evidence.confidence)}</p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
