"""Custom exceptions for the Workflow Service."""


class WorkflowServiceException(Exception):
    """Base exception for all workflow service errors."""
    pass


class DocumentProcessingError(WorkflowServiceException):
    """Raised when document processing fails."""
    pass


class OCRError(WorkflowServiceException):
    """Raised when OCR processing fails."""
    pass


class AIServiceError(WorkflowServiceException):
    """Raised when AI service calls fail."""
    pass


class StorageError(WorkflowServiceException):
    """Raised when storage operations fail."""
    pass


class DatabaseError(WorkflowServiceException):
    """Raised when database operations fail."""
    pass


class ValidationError(WorkflowServiceException):
    """Raised when validation fails."""
    pass


class DocumentNotFoundError(WorkflowServiceException):
    """Raised when a document is not found."""
    pass


class QuestionExtractionError(WorkflowServiceException):
    """Raised when question extraction fails."""
    pass


class AnswerGenerationError(WorkflowServiceException):
    """Raised when answer generation fails."""
    pass


class BundleGenerationError(WorkflowServiceException):
    """Raised when bundle generation fails."""
    pass


class ConfigurationError(WorkflowServiceException):
    """Raised when configuration is invalid."""
    pass


class AuthenticationError(WorkflowServiceException):
    """Raised when authentication fails."""
    pass


class RateLimitError(WorkflowServiceException):
    """Raised when rate limit is exceeded."""
    pass
