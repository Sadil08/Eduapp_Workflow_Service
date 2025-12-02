"""DTOs (Data Transfer Objects) for the application layer."""

from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class QuestionDTO(BaseModel):
    """DTO for question data transfer."""
    
    id: Optional[str] = None
    document_id: Optional[str] = None
    question_number: str
    question_text: str
    question_type: str
    correct_answer: Optional[str] = None
    answer_source: str = "unknown"
    alternative_answers: List[str] = Field(default_factory=list)
    marks: int = 0
    confidence_score: float = 0.0
    requires_review: bool = False
    position_in_document: int = 0
    page_number: Optional[int] = None
    diagram_ids: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class DiagramDTO(BaseModel):
    """DTO for diagram data transfer."""
    
    id: Optional[str] = None
    question_id: Optional[str] = None
    document_id: Optional[str] = None
    image_path: str
    image_url: Optional[str] = None
    diagram_type: str = "unknown"
    ai_description: Optional[str] = None
    main_elements: List[str] = Field(default_factory=list)
    labels: List[str] = Field(default_factory=list)
    measurements: List[str] = Field(default_factory=list)
    confidence_score: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class DocumentDTO(BaseModel):
    """DTO for document data transfer."""
    
    id: Optional[str] = None
    filename: str
    file_path: str
    file_size: int
    mime_type: str
    document_type: str = "unknown"
    has_questions: bool = False
    has_answers: bool = False
    processing_status: str = "pending"
    error_message: Optional[str] = None
    uploaded_by: Optional[int] = None
    uploaded_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        from_attributes = True


class PaperDTO(BaseModel):
    """DTO for paper data transfer."""
    
    id: Optional[str] = None
    bundle_id: Optional[str] = None
    document_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    subject: Optional[str] = None
    lesson: Optional[str] = None
    exam_type: Optional[str] = None
    paper_type: str = "PRACTICE"
    total_marks: int = 0
    max_free_attempts: int = 2
    question_ids: List[str] = Field(default_factory=list)
    question_count: int = 0
    synced_to_main_db: bool = False
    main_db_paper_id: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class BundleDTO(BaseModel):
    """DTO for bundle data transfer."""
    
    id: Optional[str] = None
    name: str
    description: Optional[str] = None
    subject: Optional[str] = None
    lesson: Optional[str] = None
    exam_type: Optional[str] = None
    is_past_paper: bool = False
    paper_ids: List[str] = Field(default_factory=list)
    paper_count: int = 0
    price: Optional[str] = None
    status: str = "draft"
    synced_to_main_db: bool = False
    main_db_bundle_id: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ProcessingResultDTO(BaseModel):
    """DTO for processing result."""
    
    document_id: str
    success: bool
    questions_extracted: int = 0
    diagrams_extracted: int = 0
    processing_time_ms: int = 0
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
