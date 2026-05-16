// Patient Types
export interface Patient {
  patient_id: string;
  name: string;
  age: number;
  date_of_birth: string;
  gender: 'male' | 'female' | 'other';
  blood_group?: string;
  allergies: string[];
  chronic_conditions: string[];
  emergency_contact?: string;
  created_at: string;
  total_documents: number;
  active_medications: number;
}

export interface PatientCreate {
  name: string;
  date_of_birth: string;
  gender: 'male' | 'female' | 'other';
  blood_group?: string;
  allergies?: string[];
  chronic_conditions?: string[];
  emergency_contact?: string;
}

// Document Types
export interface Document {
  document_id: string;
  patient_id: string;
  filename: string;
  document_type: string;
  uploaded_at: string;
  extracted_text?: string;
  analysis?: DocumentAnalysis;
  has_analysis: boolean;
}

export interface DocumentAnalysis {
  medications: Medication[];
  diagnoses: string[];
  lab_results: LabResult[];
  vital_signs?: VitalSigns;
  allergies?: string[];
  procedures?: string[];
  recommendations?: string[];
  key_findings: string[];
  summary: string;
}

export interface LabResult {
  test_name: string;
  value: string | number;
  unit: string;
  reference_range?: string;
  status?: 'normal' | 'high' | 'low';
}

export interface VitalSigns {
  blood_pressure?: string;
  heart_rate?: number;
  temperature?: number;
  respiratory_rate?: number;
  oxygen_saturation?: number;
}

// Medication Types
export interface Medication {
  medication_id: string;
  patient_id: string;
  medication_name: string;
  dosage: string;
  frequency: string;
  start_date: string;
  end_date?: string;
  is_active: boolean;
  prescribing_doctor?: string;
  notes?: string;
  created_at: string;
}

export interface MedicationCreate {
  patient_id: string;
  medication_name: string;
  dosage: string;
  frequency: string;
  start_date: string;
  end_date?: string;
  prescribing_doctor?: string;
  notes?: string;
}

export interface DrugInteraction {
  medication1: string;
  medication2: string;
  severity: 'low' | 'moderate' | 'high' | 'critical';
  description: string;
  recommendation: string;
}

export interface MedicationReminder {
  medication_id: string;
  medication_name: string;
  dosage: string;
  time: string;
  taken: boolean;
}

// Analytics Types
export interface HealthMetric {
  metric_id?: string;
  metric_name: string;
  value: number;
  unit: string;
  status: 'normal' | 'warning' | 'critical';
  measured_at: string;
}

export interface TimelineEvent {
  type: 'document' | 'medication' | 'metric';
  date: string;
  title: string;
  description: string;
  data: any;
}

export interface PatientDashboard {
  patient_id: string;
  patient_name: string;
  total_documents: number;
  active_medications: number;
  recent_diagnoses: string[];
  upcoming_reminders: MedicationReminder[];
  health_alerts: string[];
  recent_lab_results: LabResult[];
}

// Health Insight Types
export interface HealthInsight {
  insight: string;
  confidence: number;
  sources: string[];
  recommendations: string[];
  disclaimers: string[];
}

export interface RiskAssessment {
  condition: string;
  risk_level: 'low' | 'moderate' | 'high' | 'critical';
  contributing_factors: string[];
  preventive_measures: string[];
  when_to_consult: string;
}

// API Response Types
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}
