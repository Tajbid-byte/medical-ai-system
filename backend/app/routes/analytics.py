from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.models.database import Patient, Document, Medication, HealthMetric
from datetime import datetime, timedelta
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/patient/{patient_id}/summary")
async def get_patient_analytics(
    patient_id: str,
    db: Session = Depends(get_db)
):
    """Get analytics summary for patient"""
    
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Document statistics
    total_docs = db.query(Document).filter(Document.patient_id == patient_id).count()
    
    doc_types = db.query(
        Document.document_type,
        db.func.count(Document.document_id)
    ).filter(
        Document.patient_id == patient_id
    ).group_by(Document.document_type).all()
    
    # Medication statistics
    total_meds = db.query(Medication).filter(Medication.patient_id == patient_id).count()
    active_meds = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True
    ).count()
    
    # Recent activity
    recent_docs = db.query(Document).filter(
        Document.patient_id == patient_id
    ).order_by(Document.uploaded_at.desc()).limit(5).all()
    
    return {
        "patient_id": patient_id,
        "patient_name": patient.name,
        "statistics": {
            "total_documents": total_docs,
            "document_types": {dtype: count for dtype, count in doc_types},
            "total_medications": total_meds,
            "active_medications": active_meds,
            "allergies_count": len(patient.allergies) if patient.allergies else 0,
            "chronic_conditions_count": len(patient.chronic_conditions) if patient.chronic_conditions else 0
        },
        "recent_activity": [
            {
                "document_id": doc.document_id,
                "filename": doc.filename,
                "document_type": doc.document_type,
                "uploaded_at": doc.uploaded_at
            }
            for doc in recent_docs
        ]
    }


@router.get("/patient/{patient_id}/timeline")
async def get_patient_timeline(
    patient_id: str,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get patient health timeline"""
    
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    # Get documents in timeline
    documents = db.query(Document).filter(
        Document.patient_id == patient_id,
        Document.uploaded_at >= cutoff_date
    ).order_by(Document.uploaded_at.desc()).all()
    
    # Get medications in timeline
    medications = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.start_date >= cutoff_date.date()
    ).order_by(Medication.start_date.desc()).all()
    
    timeline = []
    
    # Add documents to timeline
    for doc in documents:
        timeline.append({
            "type": "document",
            "date": doc.uploaded_at,
            "title": f"Document: {doc.filename}",
            "description": doc.document_type,
            "data": {
                "document_id": doc.document_id,
                "document_type": doc.document_type
            }
        })
    
    # Add medications to timeline
    for med in medications:
        timeline.append({
            "type": "medication",
            "date": datetime.combine(med.start_date, datetime.min.time()),
            "title": f"Started: {med.medication_name}",
            "description": f"{med.dosage}, {med.frequency}",
            "data": {
                "medication_id": med.medication_id,
                "is_active": med.is_active
            }
        })
    
    # Sort by date
    timeline.sort(key=lambda x: x["date"], reverse=True)
    
    return {
        "patient_id": patient_id,
        "period_days": days,
        "total_events": len(timeline),
        "timeline": timeline
    }


@router.post("/patient/{patient_id}/metrics")
async def add_health_metric(
    patient_id: str,
    metric_name: str,
    value: float,
    unit: str,
    db: Session = Depends(get_db)
):
    """Add health metric measurement"""
    
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    try:
        # Determine status based on metric type and value
        status = "normal"
        
        if metric_name.lower() == "blood_pressure_systolic":
            if value > 140:
                status = "high"
            elif value < 90:
                status = "low"
        elif metric_name.lower() == "blood_glucose":
            if value > 140:
                status = "high"
            elif value < 70:
                status = "low"
        elif metric_name.lower() == "heart_rate":
            if value > 100:
                status = "high"
            elif value < 60:
                status = "low"
        
        metric = HealthMetric(
            patient_id=patient_id,
            metric_name=metric_name,
            value=value,
            unit=unit,
            status=status,
            measured_at=datetime.utcnow()
        )
        
        db.add(metric)
        db.commit()
        db.refresh(metric)
        
        return {
            "metric_id": metric.metric_id,
            "metric_name": metric.metric_name,
            "value": metric.value,
            "unit": metric.unit,
            "status": metric.status,
            "measured_at": metric.measured_at
        }
        
    except Exception as e:
        logger.error(f"Health metric creation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patient/{patient_id}/metrics/{metric_name}")
async def get_health_metric_history(
    patient_id: str,
    metric_name: str,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get health metric history"""
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    metrics = db.query(HealthMetric).filter(
        HealthMetric.patient_id == patient_id,
        HealthMetric.metric_name == metric_name,
        HealthMetric.measured_at >= cutoff_date
    ).order_by(HealthMetric.measured_at.desc()).all()
    
    if not metrics:
        return {
            "patient_id": patient_id,
            "metric_name": metric_name,
            "period_days": days,
            "data_points": 0,
            "history": []
        }
    
    # Calculate trend
    values = [m.value for m in metrics]
    trend = "stable"
    if len(values) >= 2:
        if values[0] > values[-1] * 1.1:
            trend = "increasing"
        elif values[0] < values[-1] * 0.9:
            trend = "decreasing"
    
    return {
        "patient_id": patient_id,
        "metric_name": metric_name,
        "period_days": days,
        "data_points": len(metrics),
        "current_value": metrics[0].value if metrics else None,
        "unit": metrics[0].unit if metrics else None,
        "trend": trend,
        "history": [
            {
                "value": m.value,
                "unit": m.unit,
                "status": m.status,
                "measured_at": m.measured_at
            }
            for m in metrics
        ]
    }


@router.get("/overview")
async def get_system_overview(
    db: Session = Depends(get_db)
):
    """Get system-wide analytics overview"""
    
    total_patients = db.query(Patient).count()
    total_documents = db.query(Document).count()
    total_medications = db.query(Medication).count()
    active_medications = db.query(Medication).filter(Medication.is_active == True).count()
    
    # Recent activity
    recent_docs = db.query(Document).order_by(
        Document.uploaded_at.desc()
    ).limit(10).all()
    
    return {
        "system_statistics": {
            "total_patients": total_patients,
            "total_documents": total_documents,
            "total_medications": total_medications,
            "active_medications": active_medications
        },
        "recent_activity": [
            {
                "document_id": doc.document_id,
                "patient_id": doc.patient_id,
                "filename": doc.filename,
                "document_type": doc.document_type,
                "uploaded_at": doc.uploaded_at
            }
            for doc in recent_docs
        ]
    }
