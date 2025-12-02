"""PaddleOCR service implementation."""

from typing import Dict, Any, List
from pathlib import Path
import asyncio
from functools import partial

from paddleocr import PaddleOCR
from src.application.interfaces.ports import IOCRService
from src.shared.logger import setup_logger
from src.shared.exceptions import OCRError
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
        Extract plain text from image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text as string
        """
        try:
            logger.info(f"Extracting text from {image_path}")
            
            # Run OCR in thread pool to avoid blocking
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
                        text_lines.append(line[1][0])  # line[1][0] is the text
            
            extracted_text = "\n".join(text_lines)
            logger.info(f"Extracted {len(text_lines)} lines of text")
            
            return extracted_text
            
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            raise OCRError(f"Failed to extract text: {e}")
    
    async def extract_with_layout(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract text with layout information (bounding boxes, confidence).
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with text and layout information
        """
        try:
            logger.info(f"Extracting text with layout from {image_path}")
            
            # Run OCR in thread pool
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
                        bbox = line[0]  # Bounding box coordinates
                        text_info = line[1]  # (text, confidence)
                        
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
