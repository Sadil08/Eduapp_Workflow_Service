"""MinIO storage service implementation."""

from typing import Optional
from pathlib import Path
import asyncio
from functools import partial

from minio import Minio
from minio.error import S3Error
from src.application.interfaces.ports import IStorageService
from src.shared.logger import setup_logger
from src.shared.exceptions import StorageError
from src.config import settings

logger = setup_logger(__name__)


class MinIOStorage(IStorageService):
    """MinIO storage service for S3-compatible object storage."""
    
    def __init__(self):
        """Initialize MinIO client."""
        try:
            self.client = Minio(
                settings.minio_endpoint,
                access_key=settings.minio_access_key,
                secret_key=settings.minio_secret_key,
                secure=settings.minio_secure
            )
            self.bucket_name = settings.minio_bucket_name
            self._ensure_bucket_exists()
            logger.info(f"MinIO initialized: {settings.minio_endpoint}/{self.bucket_name}")
        except Exception as e:
            logger.error(f"Failed to initialize MinIO: {e}")
            raise StorageError(f"MinIO initialization failed: {e}")
    
    def _ensure_bucket_exists(self):
        """Ensure bucket exists."""
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
                logger.info(f"Created bucket: {self.bucket_name}")
        except S3Error as e:
            raise StorageError(f"Failed to ensure bucket exists: {e}")
    
    async def upload_file(self, file_path: Path, destination: str) -> str:
        """Upload file to storage."""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                partial(self.client.fput_object, self.bucket_name, destination, str(file_path))
            )
            return destination
        except S3Error as e:
            raise StorageError(f"Upload failed: {e}")
    
    async def download_file(self, source: str, destination: Path) -> Path:
        """Download file from storage."""
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                partial(self.client.fget_object, self.bucket_name, source, str(destination))
            )
            return destination
        except S3Error as e:
            raise StorageError(f"Download failed: {e}")
    
    async def delete_file(self, file_path: str) -> bool:
        """Delete file from storage."""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                partial(self.client.remove_object, self.bucket_name, file_path)
            )
            return True
        except S3Error as e:
            raise StorageError(f"Delete failed: {e}")
    
    async def get_file_url(self, file_path: str) -> str:
        """Get presigned URL for file."""
        try:
            loop = asyncio.get_event_loop()
            url = await loop.run_in_executor(
                None,
                partial(self.client.presigned_get_object, self.bucket_name, file_path, expires=3600)
            )
            return url
        except S3Error as e:
            raise StorageError(f"Failed to generate URL: {e}")
