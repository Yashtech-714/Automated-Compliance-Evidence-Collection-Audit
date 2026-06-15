import { useMemo, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';

import { RequirementTable, type RequirementSortKey } from '../components/RequirementTable';
import { TableSkeleton } from '../components/LoadingSkeletons';
import { useAsyncData } from '../hooks/useAsyncData';
import { getRequirements } from '../services/requirementsService';
import type { RequirementRecord } from '../types';

const PAGE_SIZE = 5;

export function RequirementsPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { data, loading } = useAsyncData(getRequirements, []);
  const [search, setSearch] = useState(() => searchParams.get('q') ?? '');
  const [statusFilter, setStatusFilter] = useState('all');
  const [frameworkFilter, setFrameworkFilter] = useState('all');
  const [sortKey, setSortKey] = useState<RequirementSortKey>('id');
  const [sortDirection, setSortDirection] = useState<'asc' | 'desc'>('asc');
  const [currentPage, setCurrentPage] = useState(1);

  const frameworkOptions = useMemo(() => {
    const items = new Set((data ?? []).flatMap((item) => item.frameworks));
    return Array.from(items).sort();
  }, [data]);

  const filtered = useMemo(() => {
    const rows = (data ?? []).filter((item) => {
      const matchesSearch = [item.id, item.policyName, item.requirementText].join(' ').toLowerCase().includes(search.toLowerCase());
      const matchesStatus = statusFilter === 'all' || item.status === statusFilter;
      const matchesFramework = frameworkFilter === 'all' || item.frameworks.includes(frameworkFilter);
      return matchesSearch && matchesStatus && matchesFramework;
    });

    const sorted = [...rows].sort((a, b) => {
      const left = a[sortKey];
      const right = b[sortKey];
      const leftValue = Array.isArray(left) ? left.join(',') : String(left);
      const rightValue = Array.isArray(right) ? right.join(',') : String(right);
      return sortDirection === 'asc' ? leftValue.localeCompare(rightValue) : rightValue.localeCompare(leftValue);
    });

    return sorted;
  }, [data, search, statusFilter, frameworkFilter, sortKey, sortDirection]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const pageItems = filtered.slice((currentPage - 1) * PAGE_SIZE, currentPage * PAGE_SIZE);

  function handleSortChange(key: RequirementSortKey) {
    if (sortKey === key) {
      setSortDirection((current) => (current === 'asc' ? 'desc' : 'asc'));
      return;
    }
    setSortKey(key);
    setSortDirection('asc');
  }

  if (loading || !data) {
    return <TableSkeleton />;
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm uppercase tracking-[0.3em] text-primary">Requirements explorer</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">Explore control requirements</h1>
      </div>
      <RequirementTable
        requirements={pageItems}
        search={search}
        statusFilter={statusFilter}
        frameworkFilter={frameworkFilter}
        sortKey={sortKey}
        sortDirection={sortDirection}
        currentPage={currentPage}
        totalPages={totalPages}
        frameworkOptions={frameworkOptions}
        onSearch={(value) => {
          setSearch(value);
          setCurrentPage(1);
        }}
        onStatusFilter={(value) => {
          setStatusFilter(value);
          setCurrentPage(1);
        }}
        onFrameworkFilter={(value) => {
          setFrameworkFilter(value);
          setCurrentPage(1);
        }}
        onSortChange={handleSortChange}
        onPageChange={setCurrentPage}
        onRowClick={(id) => navigate(`/requirements/${id}`)}
      />
    </div>
  );
}
