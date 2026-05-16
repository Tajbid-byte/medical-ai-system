from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.models.database import Patient, Document, Medication
from app.models.schemas import PatientCreate, PatientResponse, PatientDashboard
from datetime import datetime, date
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=PatientResponse)
async def create_patient(
    patient_data: PatientCreate,
    db: Session = Depends(get_db)
):
    """Create new patient profile"""
    
    try:
        patient = Patient(
            name=patient_data.name,
            date_of_birth=patient_data.date_of_birth,
            gender=patient_data.gender,
            blood_group=patient_data.blood_group,
            allergies=patient_data.allergies,
            chronic_conditions=patient_data.chronic_conditions,
            emergency_contact=patient_data.emergency_contact
        )
        
        db.add(patient)
        db.commit()
        db.refresh(patient)
        
        # Calculate age
        today = date.today()
        age = today.year - patient.date_of_birth.year - (
            (today.month, today.day) < (patient.date_of_birth.month, patient.date_of_birth.day)
        )
        
        return PatientResponse(
            patient_id=patient.patient_id,
            name=patient.name,
            age=age,
            gender=patient.gender,
            blood_group=patient.blood_group,
            allergies=patient.allergies,
            chronic_conditions=patient.chronic_conditions,
            created_at=patient.created_at,
            total_documents=0,
            active_medications=0
        )
        
    except Exception as e:
        logger.error(f"Patient creation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str,
    db: Session = Depends(get_db)
):
    """Get patient by ID"""
    
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Calculate age
    today = date.today()
    age = today.year - patient.date_of_birth.year - (
        (today.month, today.day) < (patient.date_of_birth.month, patient.date_of_birth.day)
    )
    
    # Count documents and active medications
    total_docs = db.query(Document).filter(Document.patient_id == patient_id).count()
    active_meds = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True
    ).count()
    
    return PatientResponse(
        patient_id=patient.patient_id,
        name=patient.name,
        age=age,
        gender=patient.gender,
        blood_group=patient.blood_group,
        allergies=patient.allergies,
        chronic_conditions=patient.chronic_conditions,
        created_at=patient.created_at,
        total_documents=total_docs,
        active_medications=active_meds
    )


@router.get("/")
async def list_patients(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """List all patients"""
    
    patients = db.query(Patient).offset(skip).limit(limit).all()
    
    result = []
    for patient in patients:
        today = date.today()
        age = today.year - patient.date_of_birth.year - (
            (today.month, today.day) < (patient.date_of_birth.month, patient.date_of_birth.day)
        )
        
        result.append({
            "patient_id": patient.patient_id,
            "name": patient.name,
            "age": age,
            "gender": patient.gender,
            "created_at": patient.created_at
        })
    
    return {
        "total": len(patients),
        "patients": result
    }


@router.put("/{patient_id}")
async def update_patient(
    patient_id: str,
    patient_data: PatientCreate,
    db: Session = Depends(get_db)
):
    """Update patient information"""
    
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    try:
        patient.name = patient_data.name
        patient.date_of_birth = patient_data.date_of_birth
        patient.gender = patient_data.gender
        patient.blood_group = patient_data.blood_group
        patient.allergies = patient_data.allergies
        patient.chronic_conditions = patient_data.chronic_conditions
        patient.emergency_contact = patient_data.emergency_contact
        patient.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(patient)
        
        return {"message": "Patient updated successfully", "patient_id": patient.patient_id}
        
    except Exception as e:
        logger.error(f"Patient update error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{patient_id}/dashboard", response_model=PatientDashboard)
async def get_patient_dashboard(
    patient_id: str,
    db: Session = Depends(get_db)
):
    """Get patient dashboard with summary"""
    
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Get statistics
    total_docs = db.query(Document).filter(Document.patient_id == patient_id).count()
    
    active_meds = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True
    ).all()
    
    # Get recent diagnoses from documents
    recent_docs = db.query(Document).filter(
        Document.patient_id == patient_id
    ).order_by(Document.uploaded_at.desc()).limit(5).all()
    
    recent_diagnoses = []
    for doc in recent_docs:
        if doc.analysis_result and "diagnoses" in doc.analysis_result:
            recent_diagnoses.extend(doc.analysis_result["diagnoses"])
    recent_diagnoses = list(set(recent_diagnoses))[:5]  # Unique, top 5
    
    # Get medication reminders (mock for now)
    reminders = []
    for med in active_meds[:3]:
        reminders.append({
            "medication_id": med.medication_id,
            "medication_name": med.medication_name,
            "dosage": med.dosage,
            "time": "08:00",
            "taken": False
        })
    
    # Health alerts
    alerts = []
    if patient.allergies:
        alerts.append(f"⚠️ Allergies: {', '.join(patient.allergies)}")
    if patient.chronic_conditions:
        alerts.append(f"📋 Chronic: {', '.join(patient.chronic_conditions)}")
    
    return PatientDashboard(
        patient_id=patient.patient_id,
        patient_name=patient.name,
        total_documents=total_docs,
        active_medications=len(active_meds),
        recent_diagnoses=recent_diagnoses,
        upcoming_reminders=reminders,
        health_alerts=alerts,
        recent_lab_results=[]
    )
