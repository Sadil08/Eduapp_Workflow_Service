"""Value objects for document types."""

from enum import Enum


class DocumentType(str, Enum):
    """Types of documents that can be processed."""
    
    QUESTIONS_ONLY = "questions_only"
    MARKING_SCHEME = "marking_scheme"
    COMBINED = "combined"
    UNKNOWN = "unknown"
    
    def __str__(self) -> str:
        return self.value
