"""PaddleOCR service implementation."""

from typing import Dict, Any, List
from pathlib import Path
import asyncio
from functools import partial

from paddleocr import PaddleOCR
from src.application.interfaces.ports import IOCRService
from src.shared.logger import setup_logger
from src.shared.exceptions import OCRError
from src.shared.pdf_utils import convert_pdf_to_images, cleanup_temp_images
from src.config import settings

logger = setup_logger(__name__)


class PaddleOCRService(IOCRService):
    """
    PaddleOCR implementation for text extraction.
    
    Supports multiple languages and provides layout analysis.
    """
    
    def __init__(self):
        """Initialize PaddleOCR engine."""
        try:
            self.ocr_engine = PaddleOCR(
                use_angle_cls=True,
                lang=settings.paddle_ocr_lang,
                use_gpu=settings.paddle_ocr_use_gpu,
                show_log=False
            )
            logger.info("PaddleOCR initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR: {e}")
            raise OCRError(f"PaddleOCR initialization failed: {e}")
    
    async def extract_text(self, image_path: Path) -> str:
        """
        Extract plain text from image or PDF.
        
        For multi-page PDFs, processes all pages and combines text.
        
        Args:
            image_path: Path to image or PDF file
            
        Returns:
            Extracted text as string
        """
        try:
            logger.info(f"Extracting text from {image_path}")
            
            # Check if it's a PDF
            is_pdf = str(image_path).lower().endswith('.pdf')
            
            if is_pdf:
                # Convert PDF to images (one per page)
                page_images = convert_pdf_to_images(image_path)
                logger.info(f"Processing {len(page_images)} PDF pages")
                
                all_text_lines = []
                
                try:
                    # OCR each page
                    for page_num, page_path in enumerate(page_images, 1):
                        logger.debug(f"OCRing page {page_num}")
                        
                        loop = asyncio.get_event_loop()
                        result = await loop.run_in_executor(
                            None,
                            partial(self.ocr_engine.ocr, str(page_path), cls=True)
                        )
                        
                        # Extract text from this page
                        if result and result[0]:
                            for line in result[0]:
                                if line and len(line) >= 2:
                                    all_text_lines.append(line[1][0])
                    
                    extracted_text = "\n".join(all_text_lines)
                    logger.info(f"Extracted {len(all_text_lines)} total lines from {len(page_images)} pages")
                    
                    return extracted_text
                    
                finally:
                    # Clean up temporary images
                    cleanup_temp_images(page_images)
            
            else:
                # Single image file
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    None,
                    partial(self.ocr_engine.ocr, str(image_path), cls=True)
                )
                
                # Extract text from result
                text_lines = []
                if result and result[0]:
                    for line in result[0]:
                        if line and len(line) >= 2:
                            text_lines.append(line[1][0])
                
                extracted_text = "\n".join(text_lines)
                logger.info(f"Extracted {len(text_lines)} lines of text")
                
                return extracted_text
            
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            raise OCRError(f"Failed to extract text: {e}")
    
    
    async def extract_with_layout(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract text with layout information (bounding boxes, confidence).
        
        For multi-page PDFs, processes all pages and combines results.
        
        Args:
            image_path: Path to image or PDF file
            
        Returns:
            Dictionary with text and layout information
        """
        try:
            logger.info(f"Extracting text with layout from {image_path}")
            
            # Check if it's a PDF
            is_pdf = str(image_path).lower().endswith('.pdf')
            
            if is_pdf:
                # Convert PDF to images
                page_images = convert_pdf_to_images(image_path)
                logger.info(f"Processing {len(page_images)} PDF pages with layout")
                
                all_text_blocks = []
                all_text_lines = []
                
                try:
                    # Process each page
                    for page_num, page_path in enumerate(page_images, 1):
                        logger.debug(f"Processing layout for page {page_num}")
                        
                        loop = asyncio.get_event_loop()
                        result = await loop.run_in_executor(
                            None,
                            partial(self.ocr_engine.ocr, str(page_path), cls=True)
                        )
                        
                        # Parse results from this page
                        if result and result[0]:
                            for idx, line in enumerate(result[0]):
                                if line and len(line) >= 2:
                                    bbox = line[0]
                                    text_info = line[1]
                                    
                                    text = text_info[0]
                                    confidence = text_info[1]
                                    
                                    all_text_blocks.append({
                                        "text": text,
                                        "confidence": float(confidence),
                                        "bbox": bbox,
                                        "page": page_num,
                                        "line_number": len(all_text_blocks) + 1
                                    })
                                    
                                    all_text_lines.append(text)
                    
                    result_dict = {
                        "text": "\n".join(all_text_lines),
                        "blocks": all_text_blocks,
                        "total_blocks": len(all_text_blocks),
                        "total_pages": len(page_images),
                        "average_confidence": sum(b["confidence"] for b in all_text_blocks) / len(all_text_blocks) if all_text_blocks else 0.0
                    }
                    
                    logger.info(f"Extracted {len(all_text_lines)} lines from {len(page_images)} pages")
                    
                    return result_dict
                    
                finally:
                    # Clean up temporary images
                    cleanup_temp_images(page_images)
            
            else:
                # Single image file
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    None,
                    partial(self.ocr_engine.ocr, str(image_path), cls=True)
                )
                
                # Parse result with layout
                text_blocks = []
                full_text_lines = []
                
                if result and result[0]:
                    for idx, line in enumerate(result[0]):
                        if line and len(line) >= 2:
                            bbox = line[0]
                            text_info = line[1]
                            
                            text = text_info[0]
                            confidence = text_info[1]
                            
                            text_blocks.append({
                                "text": text,
                                "confidence": float(confidence),
                                "bbox": bbox,
                                "line_number": idx + 1
                            })
                            
                            full_text_lines.append(text)
                
                return {
                    "text": "\n".join(full_text_lines),
                    "blocks": text_blocks,
                    "total_blocks": len(text_blocks),
                    "average_confidence": sum(b["confidence"] for b in text_blocks) / len(text_blocks) if text_blocks else 0.0
                }
            
        except Exception as e:
            logger.error(f"Layout extraction failed: {e}")
            raise OCRError(f"Failed to extract layout: {e}")
    
    async def detect_layout(self, image_path: Path) -> List[Dict[str, Any]]:
        """
        Detect layout regions (text, tables, figures).
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of detected regions with types and bounding boxes
        """
        try:
            # For now, use basic text detection
            # Can be enhanced with PP-Structure for better layout analysis
            layout_result = await self.extract_with_layout(image_path)
            
            regions = []
            for block in layout_result.get("blocks", []):
                regions.append({
                    "type": "text",
                    "bbox": block["bbox"],
                    "confidence": block["confidence"]
                })
            
            return regions
            
        except Exception as e:
            logger.error(f"Layout detection failed: {e}")
            raise OCRError(f"Failed to detect layout: {e}")
