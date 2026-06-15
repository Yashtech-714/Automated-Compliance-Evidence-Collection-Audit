import { Modal, Badge, Button } from './ui';
import { StatusBadge } from './StatusBadge';
import type { EvidenceRecord } from '../types';
import { formatConfidence, formatDate } from '../utils/format';

export function EvidenceDetailsModal({
  evidence,
  open,
  onClose,
}: {
  evidence: EvidenceRecord | null;
  open: boolean;
  onClose: () => void;
}) {
  return (
    <Modal open={open} title="Evidence Details" onClose={onClose}>
      {evidence ? (
        <div className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <p className="text-xs uppercase text-muted-foreground">Evidence ID</p>
              <p className="font-medium">{evidence.evidenceId}</p>
            </div>
            <div>
              <p className="text-xs uppercase text-muted-foreground">Source System</p>
              <p className="font-medium">{evidence.sourceSystem}</p>
            </div>
            <div>
              <p className="text-xs uppercase text-muted-foreground">Timestamp</p>
              <p className="font-medium">{formatDate(evidence.timestamp)}</p>
            </div>
            <div>
              <p className="text-xs uppercase text-muted-foreground">Confidence</p>
              <p className="font-medium">{formatConfidence(evidence.confidence)}</p>
            </div>
          </div>
          <div>
            <p className="text-xs uppercase text-muted-foreground">Verification Status</p>
            <StatusBadge status={evidence.verificationStatus} />
          </div>
          <div>
            <p className="text-xs uppercase text-muted-foreground">Summary</p>
            <p className="mt-1 text-sm text-muted-foreground">{evidence.summary}</p>
          </div>
          <div className="flex justify-end">
            <Button variant="outline" onClick={onClose}>Close</Button>
          </div>
        </div>
      ) : null}
    </Modal>
  );
}
