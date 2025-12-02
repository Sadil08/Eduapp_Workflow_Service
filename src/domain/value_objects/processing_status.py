"""Value objects for processing status."""

from enum import Enum


class ProcessingStatus(str, Enum):
    """Status of document processing."""
    
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    
    def __str__(self) -> str:
        return self.value
    
    def is_terminal(self) -> bool:
        """Check if status is terminal (no further processing)."""
        return self in (
            ProcessingStatus.COMPLETED,
            ProcessingStatus.FAILED,
            ProcessingStatus.CANCELLED
        )
    
    def is_active(self) -> bool:
        """Check if processing is currently active."""
        return self in (
            ProcessingStatus.QUEUED,
            ProcessingStatus.PROCESSING
        )
