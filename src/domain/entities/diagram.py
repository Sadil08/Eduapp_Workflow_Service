"""Diagram entity - represents an extracted diagram or figure."""

from typing import Optional, Dict, Any, Tuple
from datetime import datetime
from dataclasses import dataclass, field


@dataclass
class Diagram:
    """
    Domain entity representing a diagram extracted from a document.
    
    Diagrams can be geometric shapes, circuit diagrams, graphs, molecular structures, etc.
    """
    
    # Identity
    id: Optional[str] = None
    question_id: Optional[str] = None
    document_id: Optional[str] = None
    
    # Image information
    image_path: str = ""
    image_url: Optional[str] = None
    
    # Diagram classification
    diagram_type: str = "unknown"  # 'geometric', 'circuit', 'graph', 'molecular', 'apparatus'
    
    # AI-generated description
    ai_description: Optional[str] = None
    main_elements: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    measurements: list[str] = field(default_factory=list)
    
    # Position in document
    bbox: Optional[Tuple[int, int, int, int]] = None  # (x1, y1, x2, y2)
    page_number: Optional[int] = None
    position_in_question: int = 0
    
    # Quality metrics
    confidence_score: float = 0.0
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def __post_init__(self):
        """Validate diagram after initialization."""
        if not self.image_path:
            raise ValueError("Image path cannot be empty")
        
        if not (0.0 <= self.confidence_score <= 1.0):
            raise ValueError("Confidence score must be between 0 and 1")
    
    def has_description(self) -> bool:
        """Check if diagram has AI-generated description."""
        return self.ai_description is not None and self.ai_description.strip() != ""
    
    def has_labels(self) -> bool:
        """Check if diagram has extracted labels."""
        return len(self.labels) > 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "id": self.id,
            "question_id": self.question_id,
            "document_id": self.document_id,
            "image_path": self.image_path,
            "image_url": self.image_url,
            "diagram_type": self.diagram_type,
            "ai_description": self.ai_description,
            "main_elements": self.main_elements,
            "labels": self.labels,
            "measurements": self.measurements,
            "bbox": self.bbox,
            "page_number": self.page_number,
            "position_in_question": self.position_in_question,
            "confidence_score": self.confidence_score,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
