import Layout from '@/components/ui/Layout';
import { useParams } from 'react-router-dom';

export default function DocumentsPage() {
  const { patientId } = useParams();
  
  return (
    <Layout>
      <div className="card">
        <h1 className="text-2xl font-bold mb-4">Documents</h1>
        <p className="text-gray-600">Patient ID: {patientId}</p>
        <p className="text-sm text-gray-500 mt-4">Upload and analyze medical documents here.</p>
      </div>
    </Layout>
  );
}
