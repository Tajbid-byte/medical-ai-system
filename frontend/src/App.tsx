import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import LandingPage from './pages/LandingPage';
import DashboardPage from './pages/DashboardPage';
import PatientsPage from './pages/PatientsPage';
import DocumentsPage from './pages/DocumentsPage';
import MedicationsPage from './pages/MedicationsPage';
import AnalyticsPage from './pages/AnalyticsPage';
import HealthInsightsPage from './pages/HealthInsightsPage';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/patients" element={<PatientsPage />} />
        <Route path="/documents/:patientId" element={<DocumentsPage />} />
        <Route path="/medications/:patientId" element={<MedicationsPage />} />
        <Route path="/analytics/:patientId" element={<AnalyticsPage />} />
        <Route path="/insights/:patientId" element={<HealthInsightsPage />} />
      </Routes>
    </Router>
  );
}

export default App;
