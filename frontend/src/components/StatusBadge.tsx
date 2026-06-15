import { Badge } from './ui';
import type { ComplianceStatus, EvidenceStatus } from '../types';

export function StatusBadge({ status }: { status: ComplianceStatus | EvidenceStatus | string }) {
  const normalized = status.toLowerCase();

  if (normalized.includes('compliant') && !normalized.includes('non')) {
    return <Badge variant="success">{status}</Badge>;
  }
  if (normalized.includes('partial') || normalized.includes('pending')) {
    return <Badge variant="warning">{status}</Badge>;
  }
  if (normalized.includes('gap') || normalized.includes('rejected') || normalized.includes('non')) {
    return <Badge variant="danger">{status}</Badge>;
  }

  return <Badge variant="neutral">{status}</Badge>;
}
