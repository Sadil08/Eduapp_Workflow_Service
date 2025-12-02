"""Shared package initialization."""

from src.shared.exceptions import *
from src.shared.logger import setup_logger
from src.shared.utils import *

__all__ = [
    "WorkflowServiceException",
    "DocumentProcessingError",
    "OCRError",
    "AIServiceError",
    "StorageError",
    "DatabaseError",
    "ValidationError",
    "setup_logger",
    "generate_uuid",
    "generate_file_hash",
    "get_timestamp",
    "sanitize_filename",
    "get_file_extension",
    "format_file_size",
    "truncate_text",
    "merge_dicts",
]
