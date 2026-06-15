import { ChevronDown, ChevronUp } from 'lucide-react';

import type { ComplianceStatus, RequirementRecord } from '../types';
import { Button, Input, Select, Table, TableCell, TableHead, TableRow } from './ui';
import { StatusBadge } from './StatusBadge';
import { formatConfidence } from '../utils/format';

export type RequirementSortKey = 'id' | 'policyName' | 'status' | 'auditFrequency';

interface Props {
  requirements: RequirementRecord[];
  search: string;
  statusFilter: string;
  frameworkFilter: string;
  sortKey: RequirementSortKey;
  sortDirection: 'asc' | 'desc';
  currentPage: number;
  totalPages: number;
  onSearch: (value: string) => void;
  onStatusFilter: (value: string) => void;
  onFrameworkFilter: (value: string) => void;
  onSortChange: (key: RequirementSortKey) => void;
  onPageChange: (value: number) => void;
  onRowClick: (id: string) => void;
  frameworkOptions: string[];
}

export function RequirementTable(props: Props) {
  return (
    <div className="space-y-4">
      <div className="grid gap-3 md:grid-cols-4">
        <Input placeholder="Search requirements" value={props.search} onChange={(event) => props.onSearch(event.target.value)} />
        <Select value={props.statusFilter} onChange={(event) => props.onStatusFilter(event.target.value)}>
          <option value="all">All Statuses</option>
          <option value="Compliant">Compliant</option>
          <option value="Partial">Partial</option>
          <option value="Non-Compliant">Non-Compliant</option>
        </Select>
        <Select value={props.frameworkFilter} onChange={(event) => props.onFrameworkFilter(event.target.value)}>
          <option value="all">All Frameworks</option>
          {props.frameworkOptions.map((framework) => (
            <option key={framework} value={framework}>{framework}</option>
          ))}
        </Select>
        <div className="text-sm text-muted-foreground md:text-right">Page {props.currentPage} of {props.totalPages}</div>
      </div>

      <div className="overflow-hidden rounded-2xl border border-border bg-card">
        <Table>
          <thead className="bg-muted/30">
            <tr>
              <TableHead>
                <button className="inline-flex items-center gap-1" onClick={() => props.onSortChange('id')}>
                  Requirement ID {props.sortKey === 'id' && (props.sortDirection === 'asc' ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />)}
                </button>
              </TableHead>
              <TableHead>
                <button className="inline-flex items-center gap-1" onClick={() => props.onSortChange('policyName')}>
                  Policy Name {props.sortKey === 'policyName' && (props.sortDirection === 'asc' ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />)}
                </button>
              </TableHead>
              <TableHead>Requirement Text</TableHead>
              <TableHead>Frameworks</TableHead>
              <TableHead>
                <button className="inline-flex items-center gap-1" onClick={() => props.onSortChange('auditFrequency')}>
                  Audit Frequency {props.sortKey === 'auditFrequency' && (props.sortDirection === 'asc' ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />)}
                </button>
              </TableHead>
              <TableHead>
                <button className="inline-flex items-center gap-1" onClick={() => props.onSortChange('status')}>
                  Status {props.sortKey === 'status' && (props.sortDirection === 'asc' ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />)}
                </button>
              </TableHead>
            </tr>
          </thead>
          <tbody>
            {props.requirements.map((item) => (
              <TableRow key={item.id} className="cursor-pointer" onClick={() => props.onRowClick(item.id)}>
                <TableCell className="font-medium">{item.id}</TableCell>
                <TableCell>{item.policyName}</TableCell>
                <TableCell className="max-w-xl text-muted-foreground">{item.requirementText}</TableCell>
                <TableCell>{item.frameworks.join(', ')}</TableCell>
                <TableCell>{item.auditFrequency}</TableCell>
                <TableCell>
                  <div className="flex items-center gap-3">
                    <StatusBadge status={item.status as ComplianceStatus} />
                    <span className="text-xs text-muted-foreground">{formatConfidence(item.confidence)}</span>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </tbody>
        </Table>
      </div>

      <div className="flex items-center justify-between gap-3">
        <Button variant="outline" disabled={props.currentPage === 1} onClick={() => props.onPageChange(props.currentPage - 1)}>
          Previous
        </Button>
        <Button variant="outline" disabled={props.currentPage === props.totalPages} onClick={() => props.onPageChange(props.currentPage + 1)}>
          Next
        </Button>
      </div>
    </div>
  );
}
