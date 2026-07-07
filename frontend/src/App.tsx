import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from '@/stores/authStore';
import MainLayout from '@/components/MainLayout';
import LoginPage from '@/pages/login';
import DashboardPage from '@/pages/dashboard';
import MembersPage from '@/pages/members';
import MeetingsPage from '@/pages/meetings';
import ActivitiesPage from '@/pages/activities';
import AiAssistantPage from '@/pages/ai-assistant';
import NotificationsPage from '@/pages/notifications';
import KnowledgePage from '@/pages/knowledge';
import AgentPage from '@/pages/agent';
import LearningPage from '@/pages/learning';
import TemplatesPage from '@/pages/templates';
import LogoPage from '@/pages/logos';
import SurveyAdminPage from '@/pages/survey-admin';

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};

const App: React.FC = () => {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<DashboardPage />} />
        <Route path="members" element={<MembersPage />} />
        <Route path="meetings" element={<MeetingsPage />} />
        <Route path="activities" element={<ActivitiesPage />} />
        <Route path="ai-assistant" element={<AiAssistantPage />} />
        <Route path="notifications" element={<NotificationsPage />} />
        <Route path="knowledge" element={<KnowledgePage />} />
        <Route path="agent" element={<AgentPage />} />
        <Route path="learning" element={<LearningPage />} />
        <Route path="templates" element={<TemplatesPage />} />
        <Route path="logos" element={<LogoPage />} />
        <Route path="survey-admin" element={<SurveyAdminPage />} />
      </Route>
    </Routes>
  );
};

export default App;
