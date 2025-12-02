"""OCR testing endpoint."""

from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import tempfile
import os

from src.infrastructure.ocr import HybridOCRService
from src.shared.logger import setup_logger
from src.shared.exceptions import OCRError

router = APIRouter(prefix="/ocr", tags=["OCR"])
logger = setup_logger(__name__)

# Initialize OCR service
ocr_service = HybridOCRService()


@router.post("/extract-text")
async def extract_text(file: UploadFile = File(...)):
    """
    Extract text from uploaded image using OCR.
    
    Supports: PDF, JPG, JPEG, PNG
    """
    try:
        # Validate file type
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        ext = file.filename.split('.')[-1].lower()
        if ext not in ['pdf', 'jpg', 'jpeg', 'png']:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {ext}. Allowed: pdf, jpg, jpeg, png"
            )
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = Path(tmp_file.name)
        
        try:
            # Extract text
            logger.info(f"Extracting text from {file.filename}")
            text = await ocr_service.extract_text(tmp_path)
            
            return {
                "success": True,
                "filename": file.filename,
                "text": text,
                "text_length": len(text),
                "lines": len(text.split('\n'))
            }
            
        finally:
            # Cleanup temp file
            if tmp_path.exists():
                os.unlink(tmp_path)
    
    except OCRError as e:
        logger.error(f"OCR failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@router.post("/extract-with-layout")
async def extract_with_layout(file: UploadFile = File(...)):
    """
    Extract text with layout information (bounding boxes, confidence).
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
            # Extract with layout
            logger.info(f"Extracting layout from {file.filename}")
            result = await ocr_service.extract_with_layout(tmp_path)
            
            return {
                "success": True,
                "filename": file.filename,
                **result
            }
            
        finally:
            if tmp_path.exists():
                os.unlink(tmp_path)
    
    except OCRError as e:
        logger.error(f"OCR failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
