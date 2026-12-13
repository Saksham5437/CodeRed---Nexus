import { lazy, Suspense } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { ROUTES } from '@/app/config/routes';
import { AdminLayout } from '@/app/layouts/AdminLayout';
import { PublicLayout } from '@/app/layouts/PublicLayout';
import { UserAppLayout } from '@/app/layouts/UserAppLayout';
import { RoleGuard } from '@/app/router/RoleGuard';
import { ForgotPasswordPage } from '@/auth/pages/ForgotPasswordPage';
import { LoginPage } from '@/auth/pages/LoginPage';
import { RegisterPage } from '@/auth/pages/RegisterPage';
import { ResetPasswordPage } from '@/auth/pages/ResetPasswordPage';
import { VerifyEmailPage } from '@/auth/pages/VerifyEmailPage';
import { RoutePlaceholder } from '@/components/shared/RoutePlaceholder';
import { LandingPage } from '@/landing/pages/LandingPage';

const DashboardPage = lazy(() =>
  import('@/user/dashboard/pages/DashboardPage').then((m) => ({ default: m.DashboardPage })),
);
const ExplorerPage = lazy(() =>
  import('@/user/explorer/pages/ExplorerPage').then((m) => ({
    default: m.ExplorerPage,
  })),
);
const AssistantBoundaryPage = lazy(() =>
  import('@/user/ai-assistant/pages/AssistantBoundaryPage').then((m) => ({
    default: m.AssistantBoundaryPage,
  })),
);
const ImpactAnalysisBoundaryPage = lazy(() =>
  import('@/user/impact-analysis/pages/ImpactAnalysisBoundaryPage').then((m) => ({
    default: m.ImpactAnalysisBoundaryPage,
  })),
);
const IngestionPage = lazy(() =>
  import('@/user/ingestion/pages/IngestionPage').then((m) => ({ default: m.IngestionPage })),
);
const GraphSearchPage = lazy(() =>
  import('@/user/graph-search/pages/GraphSearchPage').then((m) => ({
    default: m.GraphSearchPage,
  })),
);
const WorkspacesPage = lazy(() =>
  import('@/user/workspaces/pages/WorkspacesPage').then((m) => ({
    default: m.WorkspacesPage,
  })),
);
const HistoryPage = lazy(() =>
  import('@/user/history/pages/HistoryPage').then((m) => ({ default: m.HistoryPage })),
);
const SettingsPage = lazy(() =>
  import('@/user/settings/pages/SettingsPage').then((m) => ({ default: m.SettingsPage })),
);
const ProfilePage = lazy(() =>
  import('@/user/profile/pages/ProfilePage').then((m) => ({ default: m.ProfilePage })),
);

function RouteLoadingFallback() {
  return (
    <div className="border border-[var(--color-border)] bg-background-secondary p-8 font-mono text-xs uppercase tracking-[0.12em] text-muted">
      Loading workspace module...
    </div>
  );
}

export function AppRoutes() {
  return (
    <Routes>
      {/* Public & Auth Routes */}
      <Route element={<PublicLayout />}>
        <Route path={ROUTES.PUBLIC.HOME} element={<LandingPage />} />
        <Route path={ROUTES.PUBLIC.LOGIN} element={<LoginPage />} />
        <Route path={ROUTES.PUBLIC.REGISTER} element={<RegisterPage />} />
        <Route path={ROUTES.PUBLIC.FORGOT_PASSWORD} element={<ForgotPasswordPage />} />
        <Route path={ROUTES.PUBLIC.RESET_PASSWORD} element={<ResetPasswordPage />} />
        <Route path={ROUTES.PUBLIC.VERIFY_EMAIL} element={<VerifyEmailPage />} />
      </Route>

      {/* User Workspace Routes */}
      <Route element={<RoleGuard allowedRoles={['user', 'admin']} />}>
        <Route path={ROUTES.USER.ROOT} element={<UserAppLayout />}>
          <Route
            index
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <DashboardPage />
              </Suspense>
            }
          />
          <Route
            path="explorer"
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <ExplorerPage />
              </Suspense>
            }
          />
          <Route
            path="assistant"
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <AssistantBoundaryPage />
              </Suspense>
            }
          />
          <Route
            path="impact-analysis"
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <ImpactAnalysisBoundaryPage />
              </Suspense>
            }
          />
          <Route path="ingestion" element={<Suspense fallback={<RouteLoadingFallback />}><IngestionPage /></Suspense>} />
          <Route
            path="search"
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <GraphSearchPage />
              </Suspense>
            }
          />
          <Route
            path="workspaces"
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <WorkspacesPage />
              </Suspense>
            }
          />
          <Route
            path="history"
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <HistoryPage />
              </Suspense>
            }
          />
          <Route
            path="settings"
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <SettingsPage />
              </Suspense>
            }
          />
          <Route
            path="profile"
            element={
              <Suspense fallback={<RouteLoadingFallback />}>
                <ProfilePage />
              </Suspense>
            }
          />
        </Route>
      </Route>

      {/* Admin Console Routes */}
      <Route element={<RoleGuard allowedRoles={['admin']} />}>
        <Route path={ROUTES.ADMIN.ROOT} element={<AdminLayout />}>
          <Route
            index
            element={
              <RoutePlaceholder
                domain="admin"
                title="Admin Dashboard Boundary"
                path={ROUTES.ADMIN.DASHBOARD}
              />
            }
          />
          <Route
            path="users"
            element={
              <RoutePlaceholder
                domain="admin"
                title="Admin Users Boundary"
                path={ROUTES.ADMIN.USERS}
              />
            }
          />
          <Route
            path="monitoring"
            element={
              <RoutePlaceholder
                domain="admin"
                title="Admin Monitoring Boundary"
                path={ROUTES.ADMIN.MONITORING}
              />
            }
          />
          <Route
            path="audit-logs"
            element={
              <RoutePlaceholder
                domain="admin"
                title="Admin Audit Logs Boundary"
                path={ROUTES.ADMIN.AUDIT_LOGS}
              />
            }
          />
          <Route
            path="settings"
            element={
              <RoutePlaceholder
                domain="admin"
                title="Admin Settings Boundary"
                path={ROUTES.ADMIN.SETTINGS}
              />
            }
          />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to={ROUTES.PUBLIC.HOME} replace />} />
    </Routes>
  );
}

export function AppRouter() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}
