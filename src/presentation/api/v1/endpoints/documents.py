"""Document upload and processing endpoints."""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from pathlib import Path
import tempfile
import os
import shutil

from src.domain.entities.document import Document
from src.domain.value_objects import ProcessingStatus, DocumentType
from src.infrastructure.database import get_db_session
from src.infrastructure.database.repositories import DocumentRepository, QuestionRepository
from src.infrastructure.ocr import HybridOCRService
from src.infrastructure.ai import GeminiService
from src.infrastructure.storage import MinIOStorage
from src.application.use_cases import ProcessPaperUseCase
from src.application.services import TemplateManager, TemplateAwareExtractionService
from src.shared.logger import setup_logger
from src.shared.utils import generate_uuid, calculate_file_hash
from src.config import settings

router = APIRouter(prefix="/documents", tags=["Documents"])
logger = setup_logger(__name__)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    exam_board: Optional[str] = Form("Cambridge International"),
    subject_code: Optional[str] = Form(None),
    paper_number: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Upload and process a document.
    
    **Exam Metadata (Optional but Recommended)**:
    - exam_board: Exam board name (e.g., 'Cambridge International', 'Edexcel')
    - subject_code: Subject code (e.g., '9697' for History, '9709' for Math)
    - paper_number: Paper number (e.g., '1', '2', '3')
    
    Providing exam metadata enables template-based extraction for higher accuracy!
    
    This endpoint:
    1. Validates the uploaded file
    2. Matches to exam template (if metadata provided)
    3. Saves file to storage
    4. Creates a database record
    5. Triggers template-aware processing workflow
    6. Returns the processing results
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        ext = file.filename.split('.')[-1].lower()
        if ext not in settings.allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {ext}. Allowed: {', '.join(settings.allowed_extensions)}"
            )
        
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        if file_size > settings.max_file_size_bytes:
            raise HTTPException(
                status_code=400,
                detail=f"File too large: {file_size} bytes. Max: {settings.max_file_size_mb}MB"
            )
        
        logger.info(f"Received file: {file.filename} ({file_size} bytes)")
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp_file:
            tmp_file.write(content)
            tmp_path = Path(tmp_file.name)
        
        try:
            # Calculate file hash
            file_hash = calculate_file_hash(tmp_path)
            
            # Create document entity
            document = Document(
                id=generate_uuid(),
                filename=file.filename,
                file_path=str(tmp_path),  # Temporary, will update after storage upload
                file_size=file_size,
                mime_type=file.content_type or "",
                file_hash=file_hash,
                document_type=DocumentType.UNKNOWN,
                processing_status=ProcessingStatus.PENDING
            )
            
            # Initialize repositories
            document_repo = DocumentRepository(db)
            question_repo = QuestionRepository(db)
            
            # Save document to database
            document = await document_repo.create(document)
            logger.info(f"Created document record: {document.id}")
            
            # Initialize services
            ocr_service = HybridOCRService()
            ai_service = GeminiService()
            
            # Try to find matching template
            template = None
            template_manager = TemplateManager()
            template_manager.load_all_templates()
            
            if subject_code and paper_number:
                template = template_manager.get_template(
                    exam_board=exam_board or "Cambridge International",
                    subject_code=subject_code,
                    paper_number=paper_number
                )
                
                if template:
                    logger.info(f"✅ Using template: {template.subject} ({template.subject_code}) Paper {template.paper_number}")
                else:
                    logger.warning(f"⚠️  No template found for {subject_code} Paper {paper_number}. Using generic extraction.")
            else:
                logger.info("ℹ️  No exam metadata provided. Using generic extraction.")
            
            # Initialize use case
            use_case = ProcessPaperUseCase(
                document_repo=document_repo,
                question_repo=question_repo,
                ocr_service=ocr_service,
                ai_service=ai_service,
                template_manager=template_manager
            )
            
            # Execute processing workflow (with template if found)
            logger.info(f"Starting processing workflow for: {document.id}")
            result = await use_case.execute(
                document=document,
                file_path=tmp_path,
                template=template
            )
            
            # Commit transaction
            await db.commit()
            
            return {
                "success": True,
                "message": "Document uploaded and processed successfully",
                "template_used": template is not None,
                "template_info": {
                    "exam_board": template.exam_board,
                    "subject": template.subject,
                    "subject_code": template.subject_code,
                    "paper_number": template.paper_number,
                    "paper_name": template.paper_name
                } if template else None,
                **result
            }
            
        finally:
            # Cleanup temporary file
            if tmp_path.exists():
                os.unlink(tmp_path)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@router.get("/{document_id}")
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """Get document details by ID."""
    try:
        document_repo = DocumentRepository(db)
        document = await document_repo.get_by_id(document_id)
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {
            "id": document.id,
            "filename": document.filename,
            "file_size": document.file_size,
            "document_type": document.document_type.value if hasattr(document.document_type, 'value') else document.document_type,
            "has_questions": document.has_questions,
            "has_answers": document.has_answers,
            "processing_status": document.processing_status.value if hasattr(document.processing_status, 'value') else document.processing_status,
            "error_message": document.error_message,
            "uploaded_at": document.uploaded_at.isoformat() if document.uploaded_at else None,
            "processed_at": document.processed_at.isoformat() if document.processed_at else None,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{document_id}/questions")
async def get_document_questions(
    document_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """Get all questions for a document."""
    try:
        question_repo = QuestionRepository(db)
        questions = await question_repo.get_by_document_id(document_id)
        
        return {
            "document_id": document_id,
            "total_questions": len(questions),
            "questions": [
                {
                    "id": str(q.id),
                    "question_number": q.question_number,
                    "question_text": q.question_text,
                    "question_type": q.question_type.value if hasattr(q.question_type, 'value') else q.question_type,
                    "marks": q.marks,
                    "correct_answer": q.correct_answer,
                    "confidence_score": q.confidence_score,
                    "requires_review": q.requires_review,
                }
                for q in questions
            ]
        }
    
    except Exception as e:
        logger.error(f"Failed to get questions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("")
async def list_documents(
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db_session)
):
    """List all documents with pagination."""
    try:
        document_repo = DocumentRepository(db)
        documents = await document_repo.list_all(limit=limit, offset=offset)
        
        return {
            "total": len(documents),
            "limit": limit,
            "offset": offset,
            "documents": [
                {
                    "id": doc.id,
                    "filename": doc.filename,
                    "document_type": doc.document_type.value if hasattr(doc.document_type, 'value') else doc.document_type,
                    "processing_status": doc.processing_status.value if hasattr(doc.processing_status, 'value') else doc.processing_status,
                    "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else None,
                }
                for doc in documents
            ]
        }
    
    except Exception as e:
        logger.error(f"Failed to list documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """Delete a document and all associated data."""
    try:
        document_repo = DocumentRepository(db)
        deleted = await document_repo.delete(document_id)
        
        if not deleted:
            raise HTTPException(status_code=404, detail="Document not found")
        
        await db.commit()
        
        return {
            "success": True,
            "message": f"Document {document_id} deleted successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete document: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
