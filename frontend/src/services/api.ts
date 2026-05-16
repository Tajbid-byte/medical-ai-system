import axios from 'axios';
import type {
  Patient,
  PatientCreate,
  Document,
  DocumentAnalysis,
  Medication,
  MedicationCreate,
  DrugInteraction,
  HealthInsight,
  RiskAssessment,
  PatientDashboard,
  TimelineEvent,
  HealthMetric,
} from '@/types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Patient APIs
export const patientAPI = {
  create: async (data: PatientCreate): Promise<Patient> => {
    const response = await api.post('/api/patients/', data);
    return response.data;
  },

  get: async (patientId: string): Promise<Patient> => {
    const response = await api.get(`/api/patients/${patientId}`);
    return response.data;
  },

  list: async (): Promise<{ total: number; patients: Patient[] }> => {
    const response = await api.get('/api/patients/');
    return response.data;
  },

  update: async (patientId: string, data: PatientCreate): Promise<any> => {
    const response = await api.put(`/api/patients/${patientId}`, data);
    return response.data;
  },

  getDashboard: async (patientId: string): Promise<PatientDashboard> => {
    const response = await api.get(`/api/patients/${patientId}/dashboard`);
    return response.data;
  },
};

// Document APIs
export const documentAPI = {
  upload: async (file: File, patientId: string, documentType: string): Promise<Document> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('patient_id', patientId);
    formData.append('document_type', documentType);

    const response = await api.post('/api/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  analyze: async (documentId: string): Promise<DocumentAnalysis> => {
    const response = await api.post(`/api/documents/analyze/${documentId}`);
    return response.data;
  },

  get: async (documentId: string): Promise<Document> => {
    const response = await api.get(`/api/documents/${documentId}`);
    return response.data;
  },

  listByPatient: async (patientId: string): Promise<{ documents: Document[] }> => {
    const response = await api.get(`/api/documents/patient/${patientId}`);
    return response.data;
  },
};

// Medication APIs
export const medicationAPI = {
  create: async (data: MedicationCreate): Promise<Medication> => {
    const response = await api.post('/api/medications/', data);
    return response.data;
  },

  listByPatient: async (patientId: string, activeOnly = true): Promise<{ medications: Medication[] }> => {
    const response = await api.get(`/api/medications/patient/${patientId}`, {
      params: { active_only: activeOnly },
    });
    return response.data;
  },

  checkInteractions: async (patientId: string): Promise<{ interactions: DrugInteraction[] }> => {
    const response = await api.post(`/api/medications/interactions/${patientId}`);
    return response.data;
  },

  deactivate: async (medicationId: string): Promise<any> => {
    const response = await api.put(`/api/medications/${medicationId}/deactivate`);
    return response.data;
  },

  getReminders: async (patientId: string): Promise<any> => {
    const response = await api.get(`/api/medications/reminders/${patientId}`);
    return response.data;
  },
};

// Analytics APIs
export const analyticsAPI = {
  getPatientSummary: async (patientId: string): Promise<any> => {
    const response = await api.get(`/api/analytics/patient/${patientId}/summary`);
    return response.data;
  },

  getTimeline: async (patientId: string, days = 30): Promise<{ timeline: TimelineEvent[] }> => {
    const response = await api.get(`/api/analytics/patient/${patientId}/timeline`, {
      params: { days },
    });
    return response.data;
  },

  addHealthMetric: async (
    patientId: string,
    metricName: string,
    value: number,
    unit: string
  ): Promise<HealthMetric> => {
    const response = await api.post(`/api/analytics/patient/${patientId}/metrics`, null, {
      params: { metric_name: metricName, value, unit },
    });
    return response.data;
  },

  getMetricHistory: async (
    patientId: string,
    metricName: string,
    days = 30
  ): Promise<{ history: HealthMetric[] }> => {
    const response = await api.get(`/api/analytics/patient/${patientId}/metrics/${metricName}`, {
      params: { days },
    });
    return response.data;
  },
};

// Health Insights APIs
export const healthAPI = {
  getInsights: async (patientId: string, query: string): Promise<HealthInsight> => {
    const response = await api.post('/api/health/insights', {
      patient_id: patientId,
      query,
    });
    return response.data;
  },

  assessRisk: async (patientId: string, condition: string): Promise<RiskAssessment> => {
    const response = await api.post(`/api/health/risk-assessment/${patientId}`, null, {
      params: { condition },
    });
    return response.data;
  },

  simplifyText: async (text: string): Promise<{ simplified_text: string }> => {
    const response = await api.post('/api/health/simplify', null, {
      params: { text },
    });
    return response.data;
  },

  getRecommendations: async (patientId: string): Promise<any> => {
    const response = await api.get(`/api/health/recommendations/${patientId}`);
    return response.data;
  },
};

// Health check
export const healthCheck = async (): Promise<any> => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
