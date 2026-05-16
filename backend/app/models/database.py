from sqlalchemy import Column, String, DateTime, Integer, Float, Boolean, Text, JSON, ForeignKey, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()


def generate_uuid():
    """Generate UUID string"""
    return str(uuid.uuid4())


class Patient(Base):
    """Patient table"""
    __tablename__ = "patients"
    
    patient_id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    gender = Column(String(10), nullable=False)
    blood_group = Column(String(5), nullable=True)
    allergies = Column(JSON, default=list)
    chronic_conditions = Column(JSON, default=list)
    emergency_contact = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    documents = relationship("Document", back_populates="patient", cascade="all, delete-orphan")
    medications = relationship("Medication", back_populates="patient", cascade="all, delete-orphan")
    health_records = relationship("HealthRecord", back_populates="patient", cascade="all, delete-orphan")


class Document(Base):
    """Medical document table"""
    __tablename__ = "documents"
    
    document_id = Column(String, primary_key=True, default=generate_uuid)
    patient_id = Column(String, ForeignKey("patients.patient_id"), nullable=False)
    filename = Column(String(255), nullable=False)
    document_type = Column(String(50), nullable=False)
    file_path = Column(String(500), nullable=True)
    extracted_text = Column(Text, nullable=True)
    extracted_entities = Column(JSON, default=dict)
    analysis_result = Column(JSON, default=dict)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="documents")


class Medication(Base):
    """Medication table"""
    __tablename__ = "medications"
    
    medication_id = Column(String, primary_key=True, default=generate_uuid)
    patient_id = Column(String, ForeignKey("patients.patient_id"), nullable=False)
    medication_name = Column(String(200), nullable=False)
    dosage = Column(String(100), nullable=False)
    frequency = Column(String(100), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    is_active = Column(Boolean, default=True)
    prescribing_doctor = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="medications")


class HealthRecord(Base):
    """Health record table"""
    __tablename__ = "health_records"
    
    record_id = Column(String, primary_key=True, default=generate_uuid)
    patient_id = Column(String, ForeignKey("patients.patient_id"), nullable=False)
    document_id = Column(String, ForeignKey("documents.document_id"), nullable=True)
    record_type = Column(String(50), nullable=False)  # vitals, lab_result, diagnosis, etc.
    date = Column(DateTime, nullable=False)
    description = Column(Text, nullable=True)
    data = Column(JSON, default=dict)  # Flexible storage for different record types
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="health_records")


class MedicationReminder(Base):
    """Medication reminder table"""
    __tablename__ = "medication_reminders"
    
    reminder_id = Column(String, primary_key=True, default=generate_uuid)
    medication_id = Column(String, ForeignKey("medications.medication_id"), nullable=False)
    reminder_time = Column(String(10), nullable=False)  # HH:MM format
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class HealthMetric(Base):
    """Health metrics tracking table"""
    __tablename__ = "health_metrics"
    
    metric_id = Column(String, primary_key=True, default=generate_uuid)
    patient_id = Column(String, ForeignKey("patients.patient_id"), nullable=False)
    metric_name = Column(String(100), nullable=False)  # blood_pressure, glucose, weight, etc.
    value = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)
    status = Column(String(20), default="normal")  # normal, warning, critical
    measured_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
