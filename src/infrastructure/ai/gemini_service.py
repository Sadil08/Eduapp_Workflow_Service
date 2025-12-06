"""Google Gemini AI service implementation."""

from typing import Dict, Any, List, Optional
from pathlib import Path
import asyncio
import json

import google.generativeai as genai
from src.application.interfaces.ports import IAIService
from src.shared.logger import setup_logger
from src.shared.exceptions import AIServiceError
from src.config import settings

logger = setup_logger(__name__)


class GeminiService(IAIService):
    """
    Google Gemini AI service implementation.
    
    Handles document classification, question extraction, answer generation,
    and diagram description.
    """
    
    def __init__(self):
        """Initialize Gemini API."""
        try:
            genai.configure(api_key=settings.gemini_api_key)
            
            # Use the model from settings
            model_name = settings.gemini_model
            
            # Ensure proper formatting (strip models/ prefix if present)
            if model_name.startswith('models/'):
                model_name = model_name.replace('models/', '')
            
            self.model = genai.GenerativeModel(model_name)
            logger.info(f"Gemini AI initialized with model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            raise AIServiceError(f"Gemini initialization failed: {e}")
    
    async def classify_document(self, text: str) -> Dict[str, Any]:
        """
        Classify document type (questions_only, marking_scheme, combined).
        
        Args:
            text: Document text
            
        Returns:
            Classification result with type and confidence
        """
        try:
            prompt = f"""Analyze this exam paper document and classify it into one of these types:
1. "questions_only" - Contains only questions, no answers
2. "marking_scheme" - Contains answers/marking scheme, may have question numbers
3. "combined" - Contains both questions and answers together

Document text:
{text[:2000]}

Respond in JSON format:
{{
    "document_type": "questions_only|marking_scheme|combined",
    "confidence": 0.0-1.0,
    "has_questions": true|false,
    "has_answers": true|false,
    "reasoning": "brief explanation"
}}"""
            
            response = await self._generate_content(prompt)
            result = self._parse_json_response(response)
            
            logger.info(f"Document classified as: {result.get('document_type')}")
            return result
            
        except Exception as e:
            logger.error(f"Document classification failed: {e}")
            raise AIServiceError(f"Failed to classify document: {e}")
    
    async def extract_questions(
        self,
        text: str,
        max_questions: int = 20,
        custom_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Extract questions from text using AI.
        
        Args:
            text: Document text
            max_questions: Maximum questions to extract
            custom_prompt: Optional custom prompt (overrides default)
            temperature: AI temperature setting
            max_tokens: Max tokens for response
            
        Returns:
            List of question dictionaries
        """
        try:
            # Build prompt
            if custom_prompt:
                prompt = custom_prompt
            else:
                prompt = f"""Extract all questions from the following exam paper text.
For each question, provide:
- number: question number
- text: full question text
- type: question type (ESSAY, MCQ, CALCULATION, etc.)
- marks: marks allocated (if shown)

Important: 
- Ignore instructions like "Answer Question 1" or "Section A"
- Only extract actual questions students must answer
- Limit to {max_questions} questions

Text:
{text[:4000]}

Return as JSON array."""
            
            response = await self._generate_content(prompt)
            questions = self._parse_json_response(response)
            
            if not isinstance(questions, list):
                questions = [questions]
            
            logger.info(f"Extracted {len(questions)} questions")
            return questions
            
        except Exception as e:
            logger.error(f"Question extraction failed: {e}")
            raise AIServiceError(f"Failed to extract questions: {e}")
    
    async def generate_answer(self, question: str, context: str = "") -> Dict[str, Any]:
        """
        Generate answer for a question using AI.
        
        Args:
            question: Question text
            context: Optional context/subject area
            
        Returns:
            Generated answer with confidence score
        """
        try:
            prompt = f"""Generate a correct answer for this exam question.
Provide a clear, accurate answer suitable for an exam marking scheme.

Question: {question}
{f'Context: {context}' if context else ''}

Respond in JSON format:
{{
    "answer": "the correct answer",
    "explanation": "brief explanation of the answer",
    "confidence": 0.0-1.0,
    "alternative_answers": ["other acceptable answers"]
}}"""
            
            response = await self._generate_content(prompt)
            result = self._parse_json_response(response)
            
            logger.info(f"Generated answer with confidence: {result.get('confidence', 0)}")
            return result
            
        except Exception as e:
            logger.error(f"Answer generation failed: {e}")
            raise AIServiceError(f"Failed to generate answer: {e}")
    
    async def describe_diagram(self, image_path: Path, diagram_type: str = "unknown") -> Dict[str, Any]:
        """
        Generate description for a diagram using Gemini Vision.
        
        Args:
            image_path: Path to diagram image
            diagram_type: Type of diagram (geometric, circuit, graph, etc.)
            
        Returns:
            Diagram description with elements and labels
        """
        try:
            # Upload image
            image_file = genai.upload_file(str(image_path))
            
            prompt = f"""Analyze this {diagram_type} diagram from an exam paper and provide:
1. A detailed description of what the diagram shows
2. All visible labels and measurements
3. Main elements/components
4. Any mathematical relationships or formulas visible

Respond in JSON format:
{{
    "description": "detailed description",
    "labels": ["label1", "label2"],
    "measurements": ["measurement1"],
    "main_elements": ["element1", "element2"],
    "diagram_type": "geometric|circuit|graph|molecular|apparatus|other"
}}"""
            
            response = await self._generate_content_with_image(prompt, image_file)
            result = self._parse_json_response(response)
            
            logger.info(f"Generated diagram description: {diagram_type}")
            return result
            
        except Exception as e:
            logger.error(f"Diagram description failed: {e}")
            raise AIServiceError(f"Failed to describe diagram: {e}")
    
    async def _generate_content(self, prompt: str) -> str:
        """Generate content using Gemini API."""
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=settings.gemini_temperature,
                    max_output_tokens=settings.gemini_max_tokens,
                )
            )
        )
        return response.text
    
    async def _generate_content_with_image(self, prompt: str, image_file) -> str:
        """Generate content with image using Gemini Vision."""
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.model.generate_content([prompt, image_file])
        )
        return response.text
    
    def _parse_json_response(self, response: str) -> Any:
        """Parse JSON from AI response."""
        try:
            # Try to extract JSON from markdown code blocks
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()
            
            # Try to parse
            parsed = json.loads(json_str)
            return parsed
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Response content (first 500 chars): {response[:500]}")
            
            # Try to fix common issues
            try:
                # Sometimes AI uses single quotes instead of double quotes
                import re
                # Replace single quotes with double quotes for property names
                fixed_json = re.sub(r"'(\w+)':", r'"\1":', json_str)
                parsed = json.loads(fixed_json)
                logger.info("Successfully parsed JSON after fixing quotes")
                return parsed
            except:
                pass
            
            # If all parsing fails, return empty list
            logger.warning("Returning empty list due to JSON parse failure")
            return []
