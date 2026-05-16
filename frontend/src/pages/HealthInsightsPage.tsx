import Layout from '@/components/ui/Layout';
import { useParams } from 'react-router-dom';

export default function HealthInsightsPage() {
  const { patientId } = useParams();
  
  return (
    <Layout>
      <div className="card">
        <h1 className="text-2xl font-bold mb-4">Health Insights</h1>
        <p className="text-gray-600">Patient ID: {patientId}</p>
      </div>
    </Layout>
  );
}
