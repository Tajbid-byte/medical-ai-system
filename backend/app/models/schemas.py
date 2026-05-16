from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum


class DocumentType(str, Enum):
    """Medical document types"""
    PRESCRIPTION = "prescription"
    LAB_REPORT = "lab_report"
    DIAGNOSIS = "diagnosis"
    DISCHARGE_SUMMARY = "discharge_summary"
    RADIOLOGY = "radiology"
    OTHER = "other"


class Severity(str, Enum):
    """Severity levels"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


# Document Models
class DocumentUploadResponse(BaseModel):
    """Response after document upload"""
    document_id: str
    filename: str
    document_type: str
    uploaded_at: datetime
    extracted_text: Optional[str] = None


class ExtractedEntity(BaseModel):
    """Extracted medical entity"""
    entity_type: str
    value: str
    confidence: float
    context: Optional[str] = None


class DocumentAnalysis(BaseModel):
    """Complete document analysis"""
    document_id: str
    document_type: str
    entities: List[ExtractedEntity]
    medications: List[Dict[str, Any]]
    diagnoses: List[str]
    lab_results: List[Dict[str, Any]]
    summary: str
    key_findings: List[str]


# Patient Models
class PatientCreate(BaseModel):
    """Create new patient"""
    name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: date
    gender: str = Field(..., pattern="^(male|female|other)$")
    blood_group: Optional[str] = None
    allergies: List[str] = []
    chronic_conditions: List[str] = []
    emergency_contact: Optional[str] = None


class PatientResponse(BaseModel):
    """Patient response"""
    patient_id: str
    name: str
    age: int
    gender: str
    blood_group: Optional[str]
    allergies: List[str]
    chronic_conditions: List[str]
    created_at: datetime
    total_documents: int
    active_medications: int


class HealthRecord(BaseModel):
    """Patient health record entry"""
    record_id: str
    patient_id: str
    document_id: Optional[str]
    record_type: str
    date: datetime
    description: str
    data: Dict[str, Any]


# Medication Models
class MedicationCreate(BaseModel):
    """Add medication"""
    patient_id: str
    medication_name: str
    dosage: str
    frequency: str
    start_date: date
    end_date: Optional[date] = None
    prescribing_doctor: Optional[str] = None
    notes: Optional[str] = None


class MedicationResponse(BaseModel):
    """Medication response"""
    medication_id: str
    patient_id: str
    medication_name: str
    dosage: str
    frequency: str
    start_date: date
    end_date: Optional[date]
    is_active: bool
    prescribing_doctor: Optional[str]
    created_at: datetime


class DrugInteraction(BaseModel):
    """Drug interaction warning"""
    medication1: str
    medication2: str
    severity: Severity
    description: str
    recommendation: str


class MedicationReminder(BaseModel):
    """Medication reminder"""
    medication_id: str
    medication_name: str
    dosage: str
    time: str
    taken: bool = False


# Analytics Models
class HealthMetric(BaseModel):
    """Health metric data point"""
    metric_name: str
    value: float
    unit: str
    date: datetime
    status: str  # normal, warning, critical


class TrendAnalysis(BaseModel):
    """Trend analysis for health metrics"""
    metric_name: str
    current_value: float
    previous_value: float
    change_percentage: float
    trend: str  # improving, declining, stable
    insight: str


class PatientDashboard(BaseModel):
    """Patient dashboard summary"""
    patient_id: str
    patient_name: str
    total_documents: int
    active_medications: int
    recent_diagnoses: List[str]
    upcoming_reminders: List[MedicationReminder]
    health_alerts: List[str]
    recent_lab_results: List[Dict[str, Any]]


# Health Insights Models
class HealthInsightRequest(BaseModel):
    """Request for health insights"""
    patient_id: str
    query: str
    context: Optional[List[str]] = []


class HealthInsightResponse(BaseModel):
    """Health insight response"""
    insight: str
    confidence: float
    sources: List[str]
    recommendations: List[str]
    disclaimers: List[str]


class RiskAssessment(BaseModel):
    """Risk assessment for conditions"""
    condition: str
    risk_level: Severity
    contributing_factors: List[str]
    preventive_measures: List[str]
    when_to_consult: str
