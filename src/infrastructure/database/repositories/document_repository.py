"""Document repository implementation."""

from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import DocumentModel
from src.domain.entities.document import Document
from src.domain.value_objects import DocumentType, ProcessingStatus
from src.shared.logger import setup_logger

logger = setup_logger(__name__)


class DocumentRepository:
    """Repository for Document operations."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    def _get_value(self, field):
        """Get value from field - handles both enum and string."""
        return field.value if hasattr(field, 'value') else str(field)
    
    async def create(self, document: Document) -> Document:
        """Create a new document."""
        model = DocumentModel(
            id=document.id,
            filename=document.filename,
            file_path=document.file_path,
            file_size=document.file_size,
            mime_type=document.mime_type,
            file_hash=document.file_hash,
            document_type=self._get_value(document.document_type),
            has_questions=document.has_questions,
            has_answers=document.has_answers,
            processing_status=self._get_value(document.processing_status),
            error_message=document.error_message,
            uploaded_by=document.uploaded_by,
            uploaded_at=document.uploaded_at,
            processed_at=document.processed_at,
            metadata=document.metadata
        )
        
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        
        logger.info(f"Created document: {model.id}")
        return self._model_to_entity(model)
    
    async def get_by_id(self, document_id: str) -> Optional[Document]:
        """Get document by ID."""
        result = await self.session.execute(
            select(DocumentModel).where(DocumentModel.id == document_id)
        )
        model = result.scalar_one_or_none()
        
        if model:
            return self._model_to_entity(model)
        return None
    
    async def update(self, document: Document) -> Document:
        """Update existing document."""
        result = await self.session.execute(
            select(DocumentModel).where(DocumentModel.id == document.id)
        )
        model = result.scalar_one_or_none()
        
        if not model:
            raise ValueError(f"Document not found: {document.id}")
        
        # Update fields
        model.processing_status = self._get_value(document.processing_status)
        model.error_message = document.error_message
        model.document_type = self._get_value(document.document_type)
        model.has_questions = document.has_questions
        model.has_answers = document.has_answers
        model.processed_at = document.processed_at
        model.metadata = document.metadata
        
        await self.session.flush()
        await self.session.refresh(model)
        
        logger.info(f"Updated document: {model.id}")
        return self._model_to_entity(model)
    
    async def delete(self, document_id: str) -> bool:
        """Delete document."""
        result = await self.session.execute(
            select(DocumentModel).where(DocumentModel.id == document_id)
        )
        model = result.scalar_one_or_none()
        
        if model:
            await self.session.delete(model)
            logger.info(f"Deleted document: {document_id}")
            return True
        return False
    
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[Document]:
        """List all documents with pagination."""
        result = await self.session.execute(
            select(DocumentModel)
            .order_by(DocumentModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        models = result.scalars().all()
        
        return [self._model_to_entity(model) for model in models]
    
    async def list_by_status(self, status: ProcessingStatus, limit: int = 100) -> List[Document]:
        """List documents by processing status."""
        result = await self.session.execute(
            select(DocumentModel)
            .where(DocumentModel.processing_status == status.value)
            .order_by(DocumentModel.created_at.desc())
            .limit(limit)
        )
        models = result.scalars().all()
        
        return [self._model_to_entity(model) for model in models]
    
    def _model_to_entity(self, model: DocumentModel) -> Document:
        """Convert database model to domain entity."""
        return Document(
            id=str(model.id),
            filename=model.filename,
            file_path=model.file_path,
            file_size=model.file_size or 0,
            mime_type=model.mime_type or "",
            file_hash=model.file_hash,
            document_type=DocumentType(model.document_type) if model.document_type else DocumentType.UNKNOWN,
            has_questions=model.has_questions,
            has_answers=model.has_answers,
            processing_status=ProcessingStatus(model.processing_status) if model.processing_status else ProcessingStatus.PENDING,
            error_message=model.error_message,
            uploaded_by=model.uploaded_by,
            uploaded_at=model.uploaded_at,
            processed_at=model.processed_at,
            metadata=model.metadata or {}
        )
