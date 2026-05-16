from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.services.document_service import DocumentProcessor
from app.services.ai_service import MedicalAIService
from app.models.database import Document, Patient
from app.models.schemas import DocumentUploadResponse, DocumentAnalysis
from datetime import datetime
import logging

router = APIRouter()
logger = logging.getLogger(__name__)
doc_processor = DocumentProcessor()
ai_service = MedicalAIService()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    patient_id: str = Form(...),
    document_type: str = Form(...),
    db: Session = Depends(get_db)
):
    """Upload and process medical document"""
    
    # Validate patient exists
    patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    try:
        # Read file content
        content = await file.read()
        
        # Process document
        processed = doc_processor.process_document(file.filename, content)
        
        # Create database entry
        document = Document(
            patient_id=patient_id,
            filename=file.filename,
            document_type=document_type,
            extracted_text=processed["extracted_text"]
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        logger.info(f"Document uploaded: {document.document_id}")
        
        return DocumentUploadResponse(
            document_id=document.document_id,
            filename=document.filename,
            document_type=document.document_type,
            uploaded_at=document.uploaded_at,
            extracted_text=processed["extracted_text"][:500] if processed["extracted_text"] else None
        )
        
    except Exception as e:
        logger.error(f"Document upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze/{document_id}", response_model=DocumentAnalysis)
async def analyze_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """Analyze medical document with AI"""
    
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if not document.extracted_text:
        raise HTTPException(status_code=400, detail="No text extracted from document")
    
    try:
        # Perform AI analysis
        analysis = await ai_service.analyze_medical_document(
            document.extracted_text,
            document.document_type
        )
        
        # Save analysis to database
        document.analysis_result = analysis
        db.commit()
        
        # Extract entities for response
        entities = []
        for key, values in analysis.items():
            if isinstance(values, list) and key != "key_findings":
                for value in values:
                    if isinstance(value, dict):
                        entities.append({
                            "entity_type": key,
                            "value": str(value),
                            "confidence": 0.85,
                            "context": None
                        })
                    elif isinstance(value, str):
                        entities.append({
                            "entity_type": key,
                            "value": value,
                            "confidence": 0.85,
                            "context": None
                        })
        
        return DocumentAnalysis(
            document_id=document.document_id,
            document_type=document.document_type,
            entities=entities,
            medications=analysis.get("medications", []),
            diagnoses=analysis.get("diagnoses", []),
            lab_results=analysis.get("lab_results", []),
            summary=analysis.get("summary", ""),
            key_findings=analysis.get("key_findings", [])
        )
        
    except Exception as e:
        logger.error(f"Document analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patient/{patient_id}")
async def get_patient_documents(
    patient_id: str,
    db: Session = Depends(get_db)
):
    """Get all documents for a patient"""
    
    documents = db.query(Document).filter(Document.patient_id == patient_id).all()
    
    return {
        "patient_id": patient_id,
        "total_documents": len(documents),
        "documents": [
            {
                "document_id": doc.document_id,
                "filename": doc.filename,
                "document_type": doc.document_type,
                "uploaded_at": doc.uploaded_at,
                "has_analysis": bool(doc.analysis_result)
            }
            for doc in documents
        ]
    }


@router.get("/{document_id}")
async def get_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """Get document details"""
    
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "document_id": document.document_id,
        "filename": document.filename,
        "document_type": document.document_type,
        "uploaded_at": document.uploaded_at,
        "extracted_text": document.extracted_text,
        "analysis": document.analysis_result
    }
