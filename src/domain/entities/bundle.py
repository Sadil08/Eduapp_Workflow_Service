"""Bundle entity - represents a collection of papers."""

from typing import Optional, List, Dict, Any
from datetime import datetime
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass
class Bundle:
    """
    Domain entity representing a bundle of exam papers.
    
    Bundles group related papers together for sale/distribution.
    """
    
    # Identity
    id: Optional[str] = None
    
    # Bundle information
    name: str = ""
    description: Optional[str] = None
    
    # Classification
    subject: Optional[str] = None
    lesson: Optional[str] = None
    exam_type: Optional[str] = None
    is_past_paper: bool = False
    
    # Papers
    paper_ids: List[str] = field(default_factory=list)
    paper_count: int = 0
    
    # Pricing
    price: Optional[Decimal] = None
    
    # Status
    status: str = "draft"  # draft, ready, synced
    synced_to_main_db: bool = False
    main_db_bundle_id: Optional[int] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    def __post_init__(self):
        """Validate bundle after initialization."""
        if not self.name:
            raise ValueError("Bundle name cannot be empty")
        
        if self.price is not None and self.price < 0:
            raise ValueError("Price cannot be negative")
    
    def add_paper(self, paper_id: str):
        """Add a paper to the bundle."""
        if paper_id not in self.paper_ids:
            self.paper_ids.append(paper_id)
            self.paper_count = len(self.paper_ids)
            self.updated_at = datetime.utcnow()
    
    def remove_paper(self, paper_id: str):
        """Remove a paper from the bundle."""
        if paper_id in self.paper_ids:
            self.paper_ids.remove(paper_id)
            self.paper_count = len(self.paper_ids)
            self.updated_at = datetime.utcnow()
    
    def mark_as_ready(self):
        """Mark bundle as ready for sync."""
        if not self.is_complete():
            raise ValueError("Bundle is not complete")
        self.status = "ready"
        self.updated_at = datetime.utcnow()
    
    def mark_as_synced(self, main_db_id: int):
        """Mark bundle as synced to main database."""
        self.synced_to_main_db = True
        self.main_db_bundle_id = main_db_id
        self.status = "synced"
        self.updated_at = datetime.utcnow()
    
    def is_complete(self) -> bool:
        """Check if bundle has all required information."""
        return (
            bool(self.name) and
            self.paper_count > 0 and
            bool(self.subject)
        )
    
    def calculate_auto_price(self, price_per_paper: Decimal = Decimal("10.00")) -> Decimal:
        """Calculate automatic price based on paper count."""
        return price_per_paper * Decimal(self.paper_count)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "subject": self.subject,
            "lesson": self.lesson,
            "exam_type": self.exam_type,
            "is_past_paper": self.is_past_paper,
            "paper_ids": self.paper_ids,
            "paper_count": self.paper_count,
            "price": str(self.price) if self.price else None,
            "status": self.status,
            "synced_to_main_db": self.synced_to_main_db,
            "main_db_bundle_id": self.main_db_bundle_id,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
