from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.models.database import Patient, Document, Medication
from app.models.schemas import HealthInsightRequest, HealthInsightResponse, RiskAssessment
from app.services.ai_service import MedicalAIService
from datetime import date
import logging

router = APIRouter()
logger = logging.getLogger(__name__)
ai_service = MedicalAIService()


@router.post("/insights", response_model=HealthInsightResponse)
async def get_health_insights(
    request: HealthInsightRequest,
    db: Session = Depends(get_db)
):
    """Get AI-powered health insights"""
    
    # Get patient data
    patient = db.query(Patient).filter(Patient.patient_id == request.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Get patient context
    medications = db.query(Medication).filter(
        Medication.patient_id == request.patient_id,
        Medication.is_active == True
    ).all()
    
    documents = db.query(Document).filter(
        Document.patient_id == request.patient_id
    ).order_by(Document.uploaded_at.desc()).limit(5).all()
    
    # Build context
    today = date.today()
    age = today.year - patient.date_of_birth.year - (
        (today.month, today.day) < (patient.date_of_birth.month, patient.date_of_birth.day)
    )
    
    patient_context = {
        "age": age,
        "gender": patient.gender,
        "allergies": patient.allergies or [],
        "chronic_conditions": patient.chronic_conditions or [],
        "active_medications": [
            {
                "name": med.medication_name,
                "dosage": med.dosage,
                "frequency": med.frequency
            }
            for med in medications
        ],
        "recent_diagnoses": []
    }
    
    # Extract recent diagnoses
    for doc in documents:
        if doc.analysis_result and "diagnoses" in doc.analysis_result:
            patient_context["recent_diagnoses"].extend(doc.analysis_result["diagnoses"])
    
    try:
        # Get AI insights
        insights = await ai_service.generate_health_insights(patient_context, request.query)
        
        return HealthInsightResponse(
            insight=insights.get("insight", ""),
            confidence=insights.get("confidence", 0.0),
            sources=insights.get("sources", []),
            recommendations=insights.get("recommendations", []),
            disclaimers=insights.get("disclaimers", [
                "This is not medical advice.",
                "Always consult with a healthcare professional for medical decisions.",
                "Information provided is for educational purposes only."
            ])
        )
        
    except Exception as e:
        logger.error(f"Health insights error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/risk-assessment/{patient_id}", response_model=RiskAssessment)
async def assess_health_risk(
    patient_id: str,
    condition: str,
    db: Session = Depends(get_db)
):
    """Assess health risk for specific condition"""
    
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Build patient data
    medications = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True
    ).all()
    
    today = date.today()
    age = today.year - patient.date_of_birth.year - (
        (today.month, today.day) < (patient.date_of_birth.month, patient.date_of_birth.day)
    )
    
    patient_data = {
        "age": age,
        "gender": patient.gender,
        "allergies": patient.allergies or [],
        "chronic_conditions": patient.chronic_conditions or [],
        "medications": [med.medication_name for med in medications]
    }
    
    try:
        # Get risk assessment
        assessment = await ai_service.assess_health_risk(patient_data, condition)
        
        return RiskAssessment(
            condition=assessment.get("condition", condition),
            risk_level=assessment.get("risk_level", "unknown"),
            contributing_factors=assessment.get("contributing_factors", []),
            preventive_measures=assessment.get("preventive_measures", []),
            when_to_consult=assessment.get("when_to_consult", "Consult a healthcare provider for proper assessment")
        )
        
    except Exception as e:
        logger.error(f"Risk assessment error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/simplify")
async def simplify_medical_text(
    text: str
):
    """Convert medical jargon to simple language"""
    
    if not text or len(text.strip()) == 0:
        raise HTTPException(status_code=400, detail="No text provided")
    
    try:
        simplified = await ai_service.simplify_medical_text(text)
        
        return {
            "original_text": text,
            "simplified_text": simplified,
            "original_length": len(text),
            "simplified_length": len(simplified)
        }
        
    except Exception as e:
        logger.error(f"Text simplification error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recommendations/{patient_id}")
async def get_health_recommendations(
    patient_id: str,
    db: Session = Depends(get_db)
):
    """Get personalized health recommendations"""
    
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    recommendations = []
    
    # Check for medication adherence reminders
    active_meds = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True
    ).count()
    
    if active_meds > 0:
        recommendations.append({
            "category": "Medication",
            "priority": "high",
            "title": "Medication Adherence",
            "description": f"You have {active_meds} active medication(s). Set up reminders to take them on time.",
            "action": "View Medication Reminders"
        })
    
    # Check for chronic conditions
    if patient.chronic_conditions and len(patient.chronic_conditions) > 0:
        recommendations.append({
            "category": "Monitoring",
            "priority": "medium",
            "title": "Regular Monitoring",
            "description": f"Track your {', '.join(patient.chronic_conditions)} regularly.",
            "action": "Log Health Metrics"
        })
    
    # Document upload reminder
    doc_count = db.query(Document).filter(Document.patient_id == patient_id).count()
    if doc_count == 0:
        recommendations.append({
            "category": "Documents",
            "priority": "medium",
            "title": "Upload Medical Records",
            "description": "Upload your prescriptions and lab reports for better health insights.",
            "action": "Upload Document"
        })
    
    # General health tips
    recommendations.append({
        "category": "Wellness",
        "priority": "low",
        "title": "Stay Informed",
        "description": "Ask me any health questions you have. I can explain medical terms in simple language.",
        "action": "Ask a Question"
    })
    
    return {
        "patient_id": patient_id,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }
