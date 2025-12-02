"""Document entity - represents an uploaded document to be processed."""

from typing import Optional, Dict, Any
from datetime import datetime
from dataclasses import dataclass, field

from src.domain.value_objects.document_type import DocumentType
from src.domain.value_objects.processing_status import ProcessingStatus


@dataclass
class Document:
    """
    Domain entity representing an uploaded document (PDF, image, etc.).
    
    This entity tracks the document through the processing pipeline.
    """
    
    # Identity
    id: Optional[str] = None
    
    # File information
    filename: str = ""
    file_path: str = ""
    file_size: int = 0
    mime_type: str = ""
    file_hash: Optional[str] = None
    
    # Classification
    document_type: DocumentType = DocumentType.UNKNOWN
    has_questions: bool = False
    has_answers: bool = False
    
    # Processing
    processing_status: ProcessingStatus = ProcessingStatus.PENDING
    error_message: Optional[str] = None
    
    # Ownership
    uploaded_by: Optional[int] = None  # User ID from main backend
    
    # Timestamps
    uploaded_at: datetime = field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate document after initialization."""
        if not self.filename:
            raise ValueError("Filename cannot be empty")
        
        if not self.file_path:
            raise ValueError("File path cannot be empty")
        
        if self.file_size < 0:
            raise ValueError("File size cannot be negative")
    
    def mark_as_processing(self):
        """Mark document as currently being processed."""
        self.processing_status = ProcessingStatus.PROCESSING
        self.updated_at = datetime.utcnow()
    
    def mark_as_completed(self):
        """Mark document processing as completed."""
        self.processing_status = ProcessingStatus.COMPLETED
        self.processed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def mark_as_failed(self, error_message: str):
        """Mark document processing as failed."""
        self.processing_status = ProcessingStatus.FAILED
        self.error_message = error_message
        self.processed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def is_processed(self) -> bool:
        """Check if document has been processed."""
        return self.processing_status.is_terminal()
    
    def can_process(self) -> bool:
        """Check if document can be processed."""
        return self.processing_status in (
            ProcessingStatus.PENDING,
            ProcessingStatus.FAILED
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "id": self.id,
            "filename": self.filename,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "mime_type": self.mime_type,
            "file_hash": self.file_hash,
            "document_type": self.document_type.value,
            "has_questions": self.has_questions,
            "has_answers": self.has_answers,
            "processing_status": self.processing_status.value,
            "error_message": self.error_message,
            "uploaded_by": self.uploaded_by,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "metadata": self.metadata,
        }
