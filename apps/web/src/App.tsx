import { Navigate, Route, Routes } from 'react-router-dom';
import { DashboardLayout } from './components/layout/DashboardLayout';
import { TabPage } from './features/tabs/TabPage';
import { useTabs } from './api/hooks';

function IndexRedirect() {
  const { data } = useTabs();
  const first = data?.[0]?.slug;
  if (!first) return null;
  return <Navigate to={`/tab/${first}`} replace />;
}

export default function App() {
  return (
    <DashboardLayout>
      <Routes>
        <Route path="/" element={<IndexRedirect />} />
        <Route path="/tab/:slug" element={<TabPage />} />
      </Routes>
    </DashboardLayout>
  );
}
