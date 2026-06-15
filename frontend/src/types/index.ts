export type ComplianceStatus = 'Compliant' | 'Partial' | 'Non-Compliant';
export type EvidenceStatus = 'Verified' | 'Pending' | 'Gap' | 'Rejected' | 'Approved' | 'Needs_Update' | 'Needs_Review';
export type RiskSeverity = 'Critical' | 'High' | 'Medium' | 'Low';
export type FreshnessBand = 'Fresh' | 'Warning' | 'Stale' | 'Unknown';
export type GapCategory = 'missing_evidence' | 'stale_evidence' | 'low_confidence' | 'rejected_evidence';

export interface RequirementRecord {
  id: string;
  policyName: string;
  requirementText: string;
  scope: string;
  auditFrequency: string;
  frameworks: string[];
  status: ComplianceStatus;
  evidenceCount: number;
  confidence: number;
}

export interface MatchedEvidence {
  evidenceId: string;
  similarity: number;
  sourceSystem: string;
  evidenceType: string;
  timestamp: string;
  verificationStatus: string;
  confidence: number;
  summary: string;
  freshnessdays: number | null;
  freshnessBand: FreshnessBand;
}

export interface RequirementDetail extends RequirementRecord {
  narrative: string;
  evidenceIds: string[];
  matchedEvidence: MatchedEvidence[];
  timeline: TimelineEvent[];
}

export interface EvidenceRecord {
  evidenceId: string;
  sourceSystem: string;
  evidenceType: string;
  timestamp: string;
  verificationStatus: string;
  confidence: number;
  requirementId: string;
  summary: string;
  freshnessdays: number | null;
  freshnessBand: FreshnessBand;
  anomalyMarker?: string;
  location?: string;
}

export interface TimelineEvent {
  timestamp: string;
  label: string;
  detail: string;
  status: ComplianceStatus | EvidenceStatus | string;
}

export interface DashboardMetrics {
  totalRequirements: number;
  compliantRequirements: number;
  nonCompliantRequirements: number;
  partialRequirements: number;
  compliancePercentage: number;
  requirementCoverage?: number;
  avgConfidence?: number;
  evidenceFreshness?: number;
}

export interface DashboardChartData {
  statusDistribution: { name: string; value: number; color: string }[];
  frameworkCoverage: { name: string; coverage: number }[];
  trend: { month: string; compliance: number }[];
}

export interface RiskItem {
  title: string;
  description: string;
  count: number;
  severity: RiskSeverity;
}

export interface FrameworkCoverageRecord {
  name: string;
  coverage: number;
  requirementsCount: number;
  compliantCount: number;
  nonCompliantCount: number;
  mappedRequirements: string[];
}

export interface GapItem {
  category: GapCategory;
  title: string;
  requirementId: string;
  evidenceId?: string | null;
  policyName: string;
  requirementText?: string;
  severity: RiskSeverity;
  recommendation: string;
}

export interface ReportData {
  executiveSummary: {
    compliancePercentage: number;
    requirementCoverage: number;
    evidenceFreshness: number;
    avgConfidence?: number;
    totalRequirements?: number;
    compliantRequirements?: number;
    nonCompliantRequirements?: number;
    partialRequirements?: number;
    totalEvidence?: number;
    freshEvidence?: number;
  };
  requirements: RequirementRecord[];
  frameworkCoverage?: FrameworkCoverageRecord[];
  gaps?: GapItem[];
}

export interface ApiResponse<T> {
  data: T;
}
