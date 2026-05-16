from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser, JsonOutputParser
from app.config import get_settings
import logging
import json
from typing import Dict, Any, List

logger = logging.getLogger(__name__)
settings = get_settings()


class MedicalAIService:
    """AI service for medical document analysis"""
    
    def __init__(self):
        self.llm = ChatGroq(
            model=settings.GROQ_MODEL,
            groq_api_key=settings.GROQ_API_KEY,
            temperature=0.1,
            max_retries=2
        )
    
    async def analyze_medical_document(self, text: str, document_type: str) -> Dict[str, Any]:
        """Analyze medical document and extract structured information"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a medical AI assistant specializing in extracting structured information from medical documents.
            Extract the following information and return ONLY valid JSON:
            - medications: List of medications with name, dosage, frequency, duration
            - diagnoses: List of medical diagnoses or conditions mentioned
            - lab_results: List of lab test results with test name, value, unit, reference range
            - vital_signs: Blood pressure, heart rate, temperature, etc.
            - allergies: Any allergies mentioned
            - procedures: Medical procedures performed or recommended
            - recommendations: Doctor's recommendations or follow-up instructions
            - key_findings: Important clinical findings (max 5 bullet points)
            - summary: A brief 2-3 sentence summary in simple language
            
            Return the response as valid JSON only, no additional text."""),
            ("human", "Document Type: {doc_type}\n\nDocument Text:\n{text}")
        ])
        
        try:
            chain = prompt | self.llm
            response = await chain.ainvoke({
                "doc_type": document_type,
                "text": text[:8000]  # Limit text length
            })
            
            # Parse JSON response
            content = response.content.strip()
            # Remove markdown code blocks if present
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            result = json.loads(content.strip())
            return result
            
        except Exception as e:
            logger.error(f"Document analysis error: {e}")
            return {
                "medications": [],
                "diagnoses": [],
                "lab_results": [],
                "vital_signs": {},
                "allergies": [],
                "procedures": [],
                "recommendations": [],
                "key_findings": [],
                "summary": "Unable to analyze document at this time."
            }
    
    async def check_drug_interactions(self, medications: List[str]) -> List[Dict[str, Any]]:
        """Check for potential drug interactions"""
        
        if len(medications) < 2:
            return []
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a medical AI assistant specialized in drug interactions.
            Analyze the provided medications for potential interactions.
            Return ONLY valid JSON array with format:
            [
              {
                "medication1": "Drug A",
                "medication2": "Drug B",
                "severity": "low|moderate|high|critical",
                "description": "Brief description of interaction",
                "recommendation": "What to do about it"
              }
            ]
            
            If no significant interactions, return empty array []."""),
            ("human", "Medications: {meds}")
        ])
        
        try:
            chain = prompt | self.llm
            response = await chain.ainvoke({
                "meds": ", ".join(medications)
            })
            
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            interactions = json.loads(content.strip())
            return interactions if isinstance(interactions, list) else []
            
        except Exception as e:
            logger.error(f"Drug interaction check error: {e}")
            return []
    
    async def generate_health_insights(self, patient_data: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Generate health insights based on patient data"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a compassionate medical AI assistant. Provide helpful health insights in simple, non-technical language.
            
            IMPORTANT DISCLAIMERS:
            - You are NOT a replacement for professional medical advice
            - Always recommend consulting healthcare providers for concerns
            - Provide educational information, not diagnoses
            
            Return ONLY valid JSON with format:
            {
              "insight": "Main answer in simple language",
              "confidence": 0.0-1.0,
              "recommendations": ["List of actionable recommendations"],
              "when_to_consult": "When to see a doctor",
              "sources": ["Reasoning or general knowledge used"],
              "disclaimers": ["Important safety disclaimers"]
            }"""),
            ("human", "Patient Context: {context}\n\nQuestion: {query}")
        ])
        
        try:
            chain = prompt | self.llm
            response = await chain.ainvoke({
                "context": json.dumps(patient_data, default=str),
                "query": query
            })
            
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            result = json.loads(content.strip())
            return result
            
        except Exception as e:
            logger.error(f"Health insight generation error: {e}")
            return {
                "insight": "I apologize, but I'm unable to provide insights at this time.",
                "confidence": 0.0,
                "recommendations": ["Please consult with a healthcare provider"],
                "when_to_consult": "For any health concerns",
                "sources": [],
                "disclaimers": ["This is not medical advice. Always consult a healthcare professional."]
            }
    
    async def assess_health_risk(self, patient_data: Dict[str, Any], condition: str) -> Dict[str, Any]:
        """Assess health risk for specific conditions"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a medical AI assistant performing health risk assessment.
            Analyze patient data and provide risk assessment in valid JSON format:
            {
              "condition": "Condition name",
              "risk_level": "low|moderate|high|critical",
              "contributing_factors": ["List of risk factors present"],
              "protective_factors": ["List of protective factors"],
              "preventive_measures": ["Evidence-based preventive steps"],
              "when_to_consult": "When to seek medical attention"
            }"""),
            ("human", "Patient Data: {data}\n\nAssess risk for: {condition}")
        ])
        
        try:
            chain = prompt | self.llm
            response = await chain.ainvoke({
                "data": json.dumps(patient_data, default=str),
                "condition": condition
            })
            
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            result = json.loads(content.strip())
            return result
            
        except Exception as e:
            logger.error(f"Risk assessment error: {e}")
            return {
                "condition": condition,
                "risk_level": "unknown",
                "contributing_factors": [],
                "protective_factors": [],
                "preventive_measures": ["Consult with a healthcare provider"],
                "when_to_consult": "For proper assessment"
            }
    
    async def simplify_medical_text(self, medical_text: str) -> str:
        """Convert medical jargon to simple language"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a medical translator. Explain medical information in simple, everyday language that anyone can understand. Avoid medical jargon."),
            ("human", "Explain this in simple terms: {text}")
        ])
        
        try:
            chain = prompt | self.llm
            response = await chain.ainvoke({"text": medical_text})
            return response.content.strip()
        except Exception as e:
            logger.error(f"Text simplification error: {e}")
            return medical_text
