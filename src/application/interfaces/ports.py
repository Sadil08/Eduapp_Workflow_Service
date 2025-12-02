"""Port interfaces for the application layer (Dependency Inversion)."""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from pathlib import Path


class IOCRService(ABC):
    """Interface for OCR services."""
    
    @abstractmethod
    async def extract_text(self, image_path: Path) -> str:
        """Extract text from image."""
        pass
    
    @abstractmethod
    async def extract_with_layout(self, image_path: Path) -> Dict[str, Any]:
        """Extract text with layout information."""
        pass


class IAIService(ABC):
    """Interface for AI services."""
    
    @abstractmethod
    async def classify_document(self, text: str) -> Dict[str, Any]:
        """Classify document type."""
        pass
    
    @abstractmethod
    async def extract_questions(self, text: str) -> List[Dict[str, Any]]:
        """Extract questions from text."""
        pass
    
    @abstractmethod
    async def generate_answer(self, question: str, context: str) -> Dict[str, Any]:
        """Generate answer for a question."""
        pass
    
    @abstractmethod
    async def describe_diagram(self, image_path: Path, diagram_type: str) -> Dict[str, Any]:
        """Generate description for a diagram."""
        pass


class IStorageService(ABC):
    """Interface for storage services."""
    
    @abstractmethod
    async def upload_file(self, file_path: Path, destination: str) -> str:
        """Upload file to storage."""
        pass
    
    @abstractmethod
    async def download_file(self, source: str, destination: Path) -> Path:
        """Download file from storage."""
        pass
    
    @abstractmethod
    async def delete_file(self, file_path: str) -> bool:
        """Delete file from storage."""
        pass
    
    @abstractmethod
    async def get_file_url(self, file_path: str) -> str:
        """Get public URL for file."""
        pass


class IRepository(ABC):
    """Base repository interface."""
    
    @abstractmethod
    async def create(self, entity: Any) -> Any:
        """Create new entity."""
        pass
    
    @abstractmethod
    async def get_by_id(self, entity_id: str) -> Optional[Any]:
        """Get entity by ID."""
        pass
    
    @abstractmethod
    async def update(self, entity: Any) -> Any:
        """Update existing entity."""
        pass
    
    @abstractmethod
    async def delete(self, entity_id: str) -> bool:
        """Delete entity."""
        pass
    
    @abstractmethod
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[Any]:
        """List all entities with pagination."""
        pass
