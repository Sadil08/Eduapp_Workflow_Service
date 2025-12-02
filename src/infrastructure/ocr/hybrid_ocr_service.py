"""Hybrid OCR service combining multiple OCR engines."""

from typing import Dict, Any
from pathlib import Path

from src.application.interfaces.ports import IOCRService
from src.infrastructure.ocr.paddle_ocr_service import PaddleOCRService
from src.infrastructure.ocr.pix2text_service import Pix2TextService
from src.shared.logger import setup_logger
from src.shared.exceptions import OCRError

logger = setup_logger(__name__)


class HybridOCRService(IOCRService):
    """
    Hybrid OCR service that combines multiple OCR engines.
    
    Uses PaddleOCR for general text and Pix2Text for mathematical formulas.
    """
    
    def __init__(self):
        """Initialize all OCR engines."""
        self.paddle_ocr = PaddleOCRService()
        self.pix2text = Pix2TextService()
        logger.info("Hybrid OCR service initialized")
    
    async def extract_text(self, image_path: Path) -> str:
        """
        Extract text using the best available OCR engine.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text
        """
        try:
            # Try PaddleOCR first (faster and more reliable for general text)
            text = await self.paddle_ocr.extract_text(image_path)
            
            # Only use Pix2Text for image files (not PDFs) with math symbols
            is_pdf = str(image_path).lower().endswith('.pdf')
            if not is_pdf and self._has_math_symbols(text):
                try:
                    formula_text = await self.pix2text.extract_text(image_path)
                    if formula_text:  # Only merge if we got results
                        text = self._merge_ocr_results(text, formula_text)
                except Exception as e:
                    logger.warning(f"Pix2Text enhancement failed, using PaddleOCR only: {e}")
            
            return text
            
        except Exception as e:
            logger.error(f"Hybrid OCR extraction failed: {e}")
            raise OCRError(f"Failed to extract text: {e}")
    
    async def extract_with_layout(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract text with layout using hybrid approach.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with text, layout, and formula information
        """
        try:
            # Get layout from PaddleOCR
            paddle_result = await self.paddle_ocr.extract_with_layout(image_path)
            
            # Check for formulas
            text = paddle_result.get("text", "")
            has_math = self._has_math_symbols(text)
            
            result = {
                **paddle_result,
                "has_math_symbols": has_math,
                "formulas": []
            }
            
            # Extract formulas if detected
            if has_math:
                try:
                    formula_result = await self.pix2text.extract_with_layout(image_path)
                    result["formulas"] = formula_result.get("formulas", [])
                except Exception as e:
                    logger.warning(f"Formula extraction failed: {e}")
            
            return result
            
        except Exception as e:
            logger.error(f"Hybrid layout extraction failed: {e}")
            raise OCRError(f"Failed to extract layout: {e}")
    
    def _has_math_symbols(self, text: str) -> bool:
        """Check if text contains mathematical symbols."""
        math_indicators = [
            '=', '+', '-', '×', '÷', '√', '∫', '∑', '∏',
            '≤', '≥', '≠', '≈', '∞', 'π', 'θ', 'α', 'β',
            '^', '_', '/', '\\frac', '\\sqrt', '\\int'
        ]
        return any(symbol in text for symbol in math_indicators)
    
    def _merge_ocr_results(self, paddle_text: str, pix2text_result: str) -> str:
        """
        Merge results from different OCR engines.
        
        For now, prefer Pix2Text if it has LaTeX formulas, otherwise use PaddleOCR.
        Can be enhanced with more sophisticated merging logic.
        """
        if "$$" in pix2text_result or "$" in pix2text_result:
            return pix2text_result
        return paddle_text
