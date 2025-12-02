"""Interfaces package."""

from src.application.interfaces.ports import (
    IOCRService,
    IAIService,
    IStorageService,
    IRepository,
)

__all__ = [
    "IOCRService",
    "IAIService",
    "IStorageService",
    "IRepository",
]
