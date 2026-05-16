import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { patientAPI } from '@/services/api';
import type { Patient } from '@/types';
import { Users, Plus, Activity } from 'lucide-react';
import toast from 'react-hot-toast';
import Layout from '@/components/ui/Layout';
import LoadingSpinner from '@/components/ui/LoadingSpinner';

export default function DashboardPage() {
  const navigate = useNavigate();
  const [patients, setPatients] = useState<Patient[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPatients();
  }, []);

  const loadPatients = async () => {
    try {
      const data = await patientAPI.list();
      setPatients(data.patients);
    } catch (error) {
      toast.error('Failed to load patients');
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <Layout>
      <div className="max-w-7xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Patient Dashboard</h1>
            <p className="text-gray-600 mt-2">Manage your patients and their medical records</p>
          </div>
          <button
            onClick={() => navigate('/patients')}
            className="btn-primary flex items-center gap-2"
          >
            <Plus className="w-5 h-5" />
            New Patient
          </button>
        </div>

        {patients.length === 0 ? (
          <div className="text-center py-16">
            <Users className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-xl font-medium text-gray-900 mb-2">No patients yet</h3>
            <p className="text-gray-600 mb-6">Get started by adding your first patient</p>
            <button
              onClick={() => navigate('/patients')}
              className="btn-primary"
            >
              Add Patient
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {patients.map((patient) => (
              <div
                key={patient.patient_id}
                className="card-hover"
                onClick={() => navigate(`/documents/${patient.patient_id}`)}
              >
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900">{patient.name}</h3>
                    <p className="text-sm text-gray-600">
                      {patient.age} years • {patient.gender}
                    </p>
                  </div>
                  <Activity className="w-5 h-5 text-primary-600" />
                </div>
                
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Documents</span>
                    <span className="font-medium">{patient.total_documents}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Active Medications</span>
                    <span className="font-medium">{patient.active_medications}</span>
                  </div>
                  {patient.blood_group && (
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Blood Group</span>
                      <span className="font-medium">{patient.blood_group}</span>
                    </div>
                  )}
                </div>

                {patient.allergies && patient.allergies.length > 0 && (
                  <div className="mt-4 pt-4 border-t">
                    <p className="text-xs text-red-600 font-medium">
                      ⚠️ Allergies: {patient.allergies.join(', ')}
                    </p>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
}
