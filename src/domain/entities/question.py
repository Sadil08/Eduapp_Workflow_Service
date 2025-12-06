"""Question entity - represents an extracted question."""

from typing import Optional, List, Dict, Any
from datetime import datetime
from dataclasses import dataclass, field

from src.domain.value_objects.question_type import QuestionType


@dataclass
class Question:
    """
    Domain entity representing a question extracted from a paper.
    
    This is a pure domain entity with no database or framework dependencies.
    """
    
    # Identity
    id: Optional[str] = None
    document_id: Optional[str] = None
    
    # Question content
    question_number: str = ""
    question_text: str = ""
    question_type: QuestionType = QuestionType.SHORT_ANSWER
    
    # Answer information
    correct_answer: Optional[str] = None
    answer_source: str = "unknown"  # 'marking_scheme', 'ai_generated', 'manual'
    alternative_answers: List[str] = field(default_factory=list)
    
    # Scoring
    marks: int = 0
    partial_credit_criteria: List[Dict[str, Any]] = field(default_factory=list)
    
    # Quality metrics
    confidence_score: float = 0.0
    requires_review: bool = False
    
    # Position and context
    position_in_document: int = 0
    page_number: Optional[int] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Associated diagrams
    diagram_ids: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Validate question after initialization."""
        if not self.question_text:
            raise ValueError("Question text cannot be empty")
        
        # Handle None values
        if self.marks is None:
            self.marks = 0
        if self.confidence_score is None:
            self.confidence_score = 0.0
        
        if self.marks < 0:
            raise ValueError("Marks cannot be negative")
        
        if not (0.0 <= self.confidence_score <= 1.0):
            raise ValueError("Confidence score must be between 0 and 1")
    
    def is_mcq(self) -> bool:
        """Check if question is multiple choice."""
        return self.question_type == QuestionType.MCQ
    
    def has_answer(self) -> bool:
        """Check if question has a correct answer."""
        return self.correct_answer is not None and self.correct_answer.strip() != ""
    
    def needs_manual_review(self) -> bool:
        """Check if question needs manual review."""
        return (
            self.requires_review or
            self.confidence_score < 0.7 or
            not self.has_answer()
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "id": self.id,
            "document_id": self.document_id,
            "question_number": self.question_number,
            "question_text": self.question_text,
            "question_type": self.question_type.value,
            "correct_answer": self.correct_answer,
            "answer_source": self.answer_source,
            "alternative_answers": self.alternative_answers,
            "marks": self.marks,
            "partial_credit_criteria": self.partial_credit_criteria,
            "confidence_score": self.confidence_score,
            "requires_review": self.requires_review,
            "position_in_document": self.position_in_document,
            "page_number": self.page_number,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "diagram_ids": self.diagram_ids,
        }
