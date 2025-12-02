"""Paper entity - represents a complete exam paper."""

from typing import Optional, List, Dict, Any
from datetime import datetime
from dataclasses import dataclass, field


@dataclass
class Paper:
    """
    Domain entity representing a complete exam paper.
    
    A paper contains multiple questions and belongs to a bundle.
    """
    
    # Identity
    id: Optional[str] = None
    bundle_id: Optional[str] = None
    document_id: Optional[str] = None
    
    # Paper information
    name: str = ""
    description: Optional[str] = None
    
    # Classification
    subject: Optional[str] = None
    lesson: Optional[str] = None
    exam_type: Optional[str] = None
    paper_type: str = "PRACTICE"  # PRACTICE, PAST_PAPER, MOCK
    
    # Scoring
    total_marks: int = 0
    max_free_attempts: int = 2
    
    # Questions
    question_ids: List[str] = field(default_factory=list)
    question_count: int = 0
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # Sync status with main backend
    synced_to_main_db: bool = False
    main_db_paper_id: Optional[int] = None
    
    def __post_init__(self):
        """Validate paper after initialization."""
        if not self.name:
            raise ValueError("Paper name cannot be empty")
        
        if self.total_marks < 0:
            raise ValueError("Total marks cannot be negative")
        
        if self.max_free_attempts < 0:
            raise ValueError("Max free attempts cannot be negative")
    
    def add_question(self, question_id: str):
        """Add a question to the paper."""
        if question_id not in self.question_ids:
            self.question_ids.append(question_id)
            self.question_count = len(self.question_ids)
            self.updated_at = datetime.utcnow()
    
    def remove_question(self, question_id: str):
        """Remove a question from the paper."""
        if question_id in self.question_ids:
            self.question_ids.remove(question_id)
            self.question_count = len(self.question_ids)
            self.updated_at = datetime.utcnow()
    
    def calculate_total_marks(self, question_marks: List[int]):
        """Calculate total marks from question marks."""
        self.total_marks = sum(question_marks)
        self.updated_at = datetime.utcnow()
    
    def mark_as_synced(self, main_db_id: int):
        """Mark paper as synced to main database."""
        self.synced_to_main_db = True
        self.main_db_paper_id = main_db_id
        self.updated_at = datetime.utcnow()
    
    def is_complete(self) -> bool:
        """Check if paper has all required information."""
        return (
            bool(self.name) and
            self.question_count > 0 and
            self.total_marks > 0
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "id": self.id,
            "bundle_id": self.bundle_id,
            "document_id": self.document_id,
            "name": self.name,
            "description": self.description,
            "subject": self.subject,
            "lesson": self.lesson,
            "exam_type": self.exam_type,
            "paper_type": self.paper_type,
            "total_marks": self.total_marks,
            "max_free_attempts": self.max_free_attempts,
            "question_ids": self.question_ids,
            "question_count": self.question_count,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "synced_to_main_db": self.synced_to_main_db,
            "main_db_paper_id": self.main_db_paper_id,
        }
