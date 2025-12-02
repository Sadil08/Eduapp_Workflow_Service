"""Pix2Text service for mathematical formula OCR."""

from typing import Dict, Any
from pathlib import Path
import asyncio
from functools import partial

try:
    from pix2text import Pix2Text
    PIX2TEXT_AVAILABLE = True
except ImportError:
    PIX2TEXT_AVAILABLE = False

from src.application.interfaces.ports import IOCRService
from src.shared.logger import setup_logger
from src.shared.exceptions import OCRError
from src.config import settings

logger = setup_logger(__name__)


class Pix2TextService(IOCRService):
    """
    Pix2Text implementation for mathematical formula recognition.
    
    Specialized in extracting LaTeX from mathematical equations.
    """
    
    def __init__(self):
        """Initialize Pix2Text engine."""
        if not PIX2TEXT_AVAILABLE:
            logger.warning("Pix2Text not available, formula OCR will be limited")
            self.engine = None
            return
        
        try:
            self.engine = Pix2Text(
                analyzer_config=dict(model_name='mfd'),
                text_formula_ocr=True
            )
            logger.info("Pix2Text initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Pix2Text: {e}")
            self.engine = None
    
    async def extract_text(self, image_path: Path) -> str:
        """
        Extract text including mathematical formulas as LaTeX.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text with LaTeX formulas
        """
        if not self.engine:
            raise OCRError("Pix2Text engine not available")
        
        # Pix2Text doesn't support PDF, skip it
        if str(image_path).lower().endswith('.pdf'):
            logger.warning("Pix2Text doesn't support PDF files, skipping")
            return ""
        
        try:
            logger.info(f"Extracting formulas from {image_path}")
            
            # Run in thread pool
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                partial(self.engine, str(image_path))
            )
            
            # Extract text from result
            if isinstance(result, dict):
                text = result.get('text', '')
            else:
                text = str(result)
            
            logger.info(f"Extracted text with formulas: {len(text)} characters")
            return text
            
        except Exception as e:
            logger.error(f"Formula extraction failed: {e}")
            raise OCRError(f"Failed to extract formulas: {e}")
    
    async def extract_with_layout(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract formulas with position information.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with formulas and positions
        """
        if not self.engine:
            raise OCRError("Pix2Text engine not available")
        
        try:
            text = await self.extract_text(image_path)
            
            return {
                "text": text,
                "formulas": self._extract_latex_formulas(text),
                "has_formulas": "$$" in text or "$" in text
            }
            
        except Exception as e:
            logger.error(f"Formula layout extraction failed: {e}")
            raise OCRError(f"Failed to extract formula layout: {e}")
    
    def _extract_latex_formulas(self, text: str) -> list:
        """Extract LaTeX formulas from text."""
        formulas = []
        
        # Extract display math ($$...$$)
        import re
        display_math = re.findall(r'\$\$(.*?)\$\$', text, re.DOTALL)
        for formula in display_math:
            formulas.append({
                "type": "display",
                "latex": formula.strip()
            })
        
        # Extract inline math ($...$)
        inline_math = re.findall(r'(?<!\$)\$(?!\$)(.*?)(?<!\$)\$(?!\$)', text)
        for formula in inline_math:
            formulas.append({
                "type": "inline",
                "latex": formula.strip()
            })
        
        return formulas
