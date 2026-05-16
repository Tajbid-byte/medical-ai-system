from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.models.database import Medication, Patient
from app.models.schemas import MedicationCreate, MedicationResponse, DrugInteraction
from app.services.ai_service import MedicalAIService
from datetime import date
import logging

router = APIRouter()
logger = logging.getLogger(__name__)
ai_service = MedicalAIService()


@router.post("/", response_model=MedicationResponse)
async def add_medication(
    medication_data: MedicationCreate,
    db: Session = Depends(get_db)
):
    """Add new medication for patient"""
    
    # Validate patient exists
    patient = db.query(Patient).filter(Patient.patient_id == medication_data.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    try:
        medication = Medication(
            patient_id=medication_data.patient_id,
            medication_name=medication_data.medication_name,
            dosage=medication_data.dosage,
            frequency=medication_data.frequency,
            start_date=medication_data.start_date,
            end_date=medication_data.end_date,
            prescribing_doctor=medication_data.prescribing_doctor,
            notes=medication_data.notes,
            is_active=True
        )
        
        db.add(medication)
        db.commit()
        db.refresh(medication)
        
        return MedicationResponse(
            medication_id=medication.medication_id,
            patient_id=medication.patient_id,
            medication_name=medication.medication_name,
            dosage=medication.dosage,
            frequency=medication.frequency,
            start_date=medication.start_date,
            end_date=medication.end_date,
            is_active=medication.is_active,
            prescribing_doctor=medication.prescribing_doctor,
            created_at=medication.created_at
        )
        
    except Exception as e:
        logger.error(f"Medication creation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patient/{patient_id}")
async def get_patient_medications(
    patient_id: str,
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get all medications for a patient"""
    
    query = db.query(Medication).filter(Medication.patient_id == patient_id)
    
    if active_only:
        query = query.filter(Medication.is_active == True)
    
    medications = query.all()
    
    return {
        "patient_id": patient_id,
        "total_medications": len(medications),
        "medications": [
            {
                "medication_id": med.medication_id,
                "medication_name": med.medication_name,
                "dosage": med.dosage,
                "frequency": med.frequency,
                "start_date": med.start_date,
                "end_date": med.end_date,
                "is_active": med.is_active,
                "prescribing_doctor": med.prescribing_doctor
            }
            for med in medications
        ]
    }


@router.post("/interactions/{patient_id}")
async def check_drug_interactions(
    patient_id: str,
    db: Session = Depends(get_db)
):
    """Check for drug interactions in patient's medications"""
    
    # Get all active medications
    medications = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True
    ).all()
    
    if len(medications) < 2:
        return {
            "patient_id": patient_id,
            "total_medications": len(medications),
            "interactions": []
        }
    
    try:
        # Get medication names
        med_names = [med.medication_name for med in medications]
        
        # Check interactions using AI
        interactions = await ai_service.check_drug_interactions(med_names)
        
        return {
            "patient_id": patient_id,
            "total_medications": len(medications),
            "medication_names": med_names,
            "interactions_found": len(interactions),
            "interactions": interactions
        }
        
    except Exception as e:
        logger.error(f"Drug interaction check error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{medication_id}/deactivate")
async def deactivate_medication(
    medication_id: str,
    db: Session = Depends(get_db)
):
    """Deactivate a medication"""
    
    medication = db.query(Medication).filter(Medication.medication_id == medication_id).first()
    if not medication:
        raise HTTPException(status_code=404, detail="Medication not found")
    
    try:
        medication.is_active = False
        medication.end_date = date.today()
        db.commit()
        
        return {
            "message": "Medication deactivated successfully",
            "medication_id": medication_id
        }
        
    except Exception as e:
        logger.error(f"Medication deactivation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{medication_id}")
async def get_medication(
    medication_id: str,
    db: Session = Depends(get_db)
):
    """Get medication details"""
    
    medication = db.query(Medication).filter(Medication.medication_id == medication_id).first()
    if not medication:
        raise HTTPException(status_code=404, detail="Medication not found")
    
    return {
        "medication_id": medication.medication_id,
        "patient_id": medication.patient_id,
        "medication_name": medication.medication_name,
        "dosage": medication.dosage,
        "frequency": medication.frequency,
        "start_date": medication.start_date,
        "end_date": medication.end_date,
        "is_active": medication.is_active,
        "prescribing_doctor": medication.prescribing_doctor,
        "notes": medication.notes,
        "created_at": medication.created_at
    }


@router.get("/reminders/{patient_id}")
async def get_medication_reminders(
    patient_id: str,
    db: Session = Depends(get_db)
):
    """Get medication reminders for patient (simplified version)"""
    
    medications = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True
    ).all()
    
    reminders = []
    for med in medications:
        # Parse frequency to generate reminder times
        times = []
        freq_lower = med.frequency.lower()
        
        if "once" in freq_lower or "daily" in freq_lower:
            times = ["08:00"]
        elif "twice" in freq_lower or "bid" in freq_lower:
            times = ["08:00", "20:00"]
        elif "three" in freq_lower or "tid" in freq_lower:
            times = ["08:00", "14:00", "20:00"]
        elif "four" in freq_lower or "qid" in freq_lower:
            times = ["08:00", "12:00", "16:00", "20:00"]
        else:
            times = ["08:00"]
        
        for time in times:
            reminders.append({
                "medication_id": med.medication_id,
                "medication_name": med.medication_name,
                "dosage": med.dosage,
                "time": time,
                "taken": False
            })
    
    return {
        "patient_id": patient_id,
        "date": date.today().isoformat(),
        "total_reminders": len(reminders),
        "reminders": reminders
    }
