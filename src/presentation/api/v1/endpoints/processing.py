"""Combined workflow endpoint for full document processing."""

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from pathlib import Path
import tempfile
import os
from typing import Dict, Any

from src.infrastructure.ocr import HybridOCRService
from src.infrastructure.ai import GeminiService
from src.shared.logger import setup_logger
from src.shared.exceptions import OCRError, AIServiceError

router = APIRouter(prefix="/process", tags=["Processing"])
logger = setup_logger(__name__)

# Initialize services
ocr_service = HybridOCRService()
ai_service = GeminiService()


@router.post("/document")
async def process_document(file: UploadFile = File(...)):
    """
    Complete document processing workflow:
    1. OCR text extraction
    2. Document classification
    3. Question extraction
    
    This is a simplified version for testing. Full workflow will use use cases.
    """
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        ext = file.filename.split('.')[-1].lower()
        if ext not in ['pdf', 'jpg', 'jpeg', 'png']:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")
        
        # Save temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = Path(tmp_file.name)
        
        try:
            logger.info(f"Processing document: {file.filename}")
            
            # Step 1: OCR
            logger.info("Step 1: OCR extraction")
            ocr_result = await ocr_service.extract_with_layout(tmp_path)
            text = ocr_result.get("text", "")
            
            if not text or len(text) < 10:
                raise HTTPException(
                    status_code=400,
                    detail="No text could be extracted from the document"
                )
            
            # Step 2: Classification
            logger.info("Step 2: Document classification")
            classification = await ai_service.classify_document(text)
            
            # Step 3: Question extraction (if document has questions)
            questions = []
            if classification.get("has_questions", False):
                logger.info("Step 3: Question extraction")
                try:
                    questions = await ai_service.extract_questions(text)
                except Exception as e:
                    logger.warning(f"Question extraction failed: {e}")
            
            return {
                "success": True,
                "filename": file.filename,
                "ocr": {
                    "text_length": len(text),
                    "blocks": len(ocr_result.get("blocks", [])),
                    "average_confidence": ocr_result.get("average_confidence", 0),
                    "has_math_symbols": ocr_result.get("has_math_symbols", False)
                },
                "classification": classification,
                "questions": {
                    "total": len(questions),
                    "extracted": questions[:5] if len(questions) > 5 else questions  # Limit to 5 for demo
                },
                "processing_steps": [
                    "OCR extraction completed",
                    "Document classification completed",
                    f"Extracted {len(questions)} questions" if questions else "No questions extracted"
                ]
            }
            
        finally:
            if tmp_path.exists():
                os.unlink(tmp_path)
    
    except (OCRError, AIServiceError) as e:
        logger.error(f"Processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@router.get("/status")
async def get_processing_status():
    """
    Get processing service status.
    """
    return {
        "status": "operational",
        "services": {
            "ocr": "ready",
            "ai": "ready",
            "storage": "ready"
        },
        "capabilities": [
            "OCR text extraction",
            "Document classification",
            "Question extraction",
            "Answer generation",
            "Diagram detection"
        ]
    }
