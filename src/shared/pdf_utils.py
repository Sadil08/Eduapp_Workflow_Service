"""PDF utilities for multi-page processing."""

from typing import List
from pathlib import Path
import tempfile
import os

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False

from src.shared.logger import setup_logger

logger = setup_logger(__name__)


def convert_pdf_to_images(pdf_path: Path, dpi: int = 300) -> List[Path]:
    """
    Convert PDF to list of image files (one per page).
    
    Args:
        pdf_path: Path to PDF file
        dpi: Resolution for conversion (default 300 for good OCR quality)
        
    Returns:
        List of paths to temporary image files
        
    Raises:
        ImportError: If pdf2image is not installed
        Exception: If conversion fails
    """
    if not PDF2IMAGE_AVAILABLE:
        raise ImportError(
            "pdf2image is required for multi-page PDF processing. "
            "Install with: pip install pdf2image"
        )
    
    try:
        logger.info(f"Converting PDF to images: {pdf_path} (DPI={dpi})")
        
        # Convert PDF pages to PIL Images
        images = convert_from_path(str(pdf_path), dpi=dpi)
        
        logger.info(f"Converted {len(images)} pages")
        
        # Save images to temporary files
        temp_files = []
        temp_dir = tempfile.mkdtemp(prefix="pdf_pages_")
        
        for i, image in enumerate(images):
            temp_path = Path(temp_dir) / f"page_{i+1:03d}.png"
            image.save(temp_path, "PNG")
            temp_files.append(temp_path)
            logger.debug(f"Saved page {i+1} to {temp_path}")
        
        return temp_files
        
    except Exception as e:
        logger.error(f"PDF to image conversion failed: {e}")
        raise


def cleanup_temp_images(image_paths: List[Path]):
    """
    Clean up temporary image files and their directory.
    
    Args:
        image_paths: List of temporary image file paths to delete
    """
    if not image_paths:
        return
    
    try:
        # Delete all image files
        for img_path in image_paths:
            if img_path.exists():
                os.unlink(img_path)
        
        # Delete the temp directory
        temp_dir = image_paths[0].parent
        if temp_dir.exists():
            os.rmdir(temp_dir)
            
        logger.debug(f"Cleaned up {len(image_paths)} temporary images")
        
    except Exception as e:
        logger.warning(f"Failed to cleanup temporary images: {e}")
