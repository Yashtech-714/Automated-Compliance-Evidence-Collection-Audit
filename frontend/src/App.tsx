import { Navigate, Route, Routes } from 'react-router-dom';

import { AppShell } from './layouts/AppShell';
import { ErrorBoundary } from './components/ErrorBoundary';
import { DashboardPage } from './pages/DashboardPage';
import { RequirementsPage } from './pages/RequirementsPage';
import { RequirementDetailPage } from './pages/RequirementDetailPage';
import { EvidencePage } from './pages/EvidencePage';
import { GapAnalysisPage } from './pages/GapAnalysisPage';
import { FrameworksPage } from './pages/FrameworksPage';
import { ReportsPage } from './pages/ReportsPage';

export default function App() {
  return (
    <ErrorBoundary>
      <AppShell>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/requirements" element={<RequirementsPage />} />
          <Route path="/requirements/:id" element={<RequirementDetailPage />} />
          <Route path="/evidence" element={<EvidencePage />} />
          <Route path="/gaps" element={<GapAnalysisPage />} />
          <Route path="/frameworks" element={<FrameworksPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AppShell>
    </ErrorBoundary>
  );
}
