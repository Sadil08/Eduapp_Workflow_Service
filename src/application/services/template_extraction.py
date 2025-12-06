"""Template-aware question extraction service."""

import re
import json
from typing import List, Dict, Any, Optional
from pathlib import Path

from src.application.schemas.exam_template import ExamTemplate, QuestionTypeEnum
from src.application.services.template_manager import TemplateManager
from src.infrastructure.ai import GeminiService
from src.domain.entities.question import Question
from src.domain.value_objects import QuestionType
from src.shared.logger import setup_logger
from src.shared.utils import generate_uuid

logger = setup_logger(__name__)


class TemplateAwareExtractionService:
    """
    Enhanced question extraction using exam templates.
    
    This service uses template-specific rules and AI prompts to dramatically
    improve extraction accuracy for different exam boards and papers.
    """
    
    def __init__(
        self,
        template_manager: TemplateManager,
        ai_service: GeminiService
    ):
        self.template_manager = template_manager
        self.ai_service = ai_service
    
    async def extract_questions(
        self,
        text: str,
        template: ExamTemplate,
        document_id: str
    ) -> List[Question]:
        """
        Extract questions using template-specific rules.
        
        Args:
            text: OCR extracted text
            template: Exam template with extraction rules
            document_id: Document ID to associate with questions
            
        Returns:
            List of extracted Question entities
        """
        logger.info(f"Extracting questions using template: {template.subject_code} Paper {template.paper_number}")
        
        # Step 1: Pre-process text (remove instructions)
        cleaned_text = self._preprocess_text(text, template)
        logger.info(f"Step 1 complete: Preprocessed text")
        
        # Step 2: Extract with template-aware AI prompt
        raw_questions = await self._extract_with_ai(cleaned_text, template)
        logger.info(f"Step 2 complete: AI extracted {len(raw_questions)} raw questions")
        
        # Step 3: Parse and validate
        questions = self._parse_questions(raw_questions, template, document_id)
        logger.info(f"Step 3 complete: Parsed {len(questions)} questions")
        
        # Step 4: Validate against template rules
        validated_questions = self._validate_questions(questions, template)
        logger.info(f"Step 4 complete: Validated {len(validated_questions)} questions")
        
        logger.info(f"Extracted {len(validated_questions)} questions")
        return validated_questions
    
    def _preprocess_text(self, text: str, template: ExamTemplate) -> str:
        """Remove instructions and irrelevant text based on template patterns."""
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Skip empty lines
            if not line.strip():
                continue
            
            # Check against ignore patterns
            should_ignore = False
            for pattern in template.ignore_patterns:
                if re.match(pattern, line.strip(), re.IGNORECASE):
                    should_ignore = True
                    logger.debug(f"Ignoring line: {line[:50]}...")
                    break
            
            if not should_ignore:
                cleaned_lines.append(line)
        
        cleaned_text = '\n'.join(cleaned_lines)
        logger.info(f"Cleaned text: {len(text)} -> {len(cleaned_text)} characters")
        
        return cleaned_text
    
    async def _extract_with_ai(
        self,
        text: str,
        template: ExamTemplate
    ) -> List[Dict[str, Any]]:
        """Use template-specific AI prompt for extraction."""
        
        # Build enhanced prompt with template info
        prompt = self._build_extraction_prompt(text, template)
        
        # Call Gemini with template-specific settings
        try:
            response = await self.ai_service.extract_questions(
                text=text,  # Use the cleaned text passed in
                custom_prompt=prompt,
                temperature=template.ai_prompt.temperature,
                max_tokens=template.ai_prompt.max_tokens
            )
            
            return response if isinstance(response, list) else []
            
        except Exception as e:
            logger.error(f"AI extraction failed: {e}")
            return []
    
    def _build_extraction_prompt(self, text: str, template: ExamTemplate) -> str:
        """Build template-specific extraction prompt."""
        
        prompt_parts = [
            template.ai_prompt.system,
            "",
            "EXTRACTION RULES:",
            f"- Question number pattern: {template.question_number_pattern.description}",
            f"- Allowed question types: {', '.join([qt for qt in template.allowed_question_types])}",
            f"- Expected questions: {template.validation_rules.min_questions}-{template.validation_rules.max_questions}",
        ]
        
        if template.marks_pattern:
            prompt_parts.append(f"- Marks pattern: {template.marks_pattern.description}")
        
        if template.ai_prompt.few_shot_examples:
            prompt_parts.append("\nEXAMPLES:")
            for example in template.ai_prompt.few_shot_examples:
                prompt_parts.append(f"\nInput: {example.input}")
                prompt_parts.append(f"Output: {json.dumps(example.output, ensure_ascii=False)}")
        
        prompt_parts.append("\n\nIMPORTANT: Return ONLY a valid JSON array. Each question must be a JSON object with fields: number, text, type, marks.")
        prompt_parts.append("Example format: [{\"number\": \"1\", \"text\": \"...\", \"type\": \"ESSAY\", \"marks\": 0}]")
        prompt_parts.append("\nNow extract questions from this text:")
        prompt_parts.append(text[:8000])  # Increased limit to handle full exam papers (was 3000)
        
        return '\n'.join(prompt_parts)
    
    def _parse_questions(
        self,
        raw_questions: List[Dict[str, Any]],
        template: ExamTemplate,
        document_id: str
    ) -> List[Question]:
        """Parse raw AI output into Question entities."""
        
        questions = []
        
        for idx, q_data in enumerate(raw_questions):
            try:
                # Map question type
                q_type_str = q_data.get("question_type") or q_data.get("type", template.default_question_type)
                
                # Convert to QuestionType enum
                try:
                    question_type = QuestionType[q_type_str.upper()]
                except (KeyError, AttributeError):
                    question_type = QuestionType.SHORT_ANSWER
                
                question = Question(
                    id=generate_uuid(),
                    document_id=document_id,
                    question_number=str(q_data.get("number", idx + 1)),
                    question_text=q_data.get("text", ""),
                    question_type=question_type,
                    marks=int(q_data.get("marks", 0)) if q_data.get("marks") else 0,
                    position_in_document=idx,
                    confidence_score=0.9,  # High confidence with template
                    metadata={
                        "template_matched": True,
                        "exam_board": template.exam_board,
                        "subject_code": template.subject_code,
                        "paper_number": template.paper_number
                    }
                )
                
                questions.append(question)
                
            except Exception as e:
                logger.warning(f"Failed to parse question {idx}: {e}")
                continue
        
        return questions
    
    def _validate_questions(
        self,
        questions: List[Question],
        template: ExamTemplate
    ) -> List[Question]:
        """Validate extracted questions against template rules."""
        
        validated = []
        rules = template.validation_rules
        
        for q in questions:
            # Check length
            if len(q.question_text) < rules.min_question_length:
                logger.warning(f"Question {q.question_number} too short, skipping")
                continue
            
            if len(q.question_text) > rules.max_question_length:
                logger.warning(f"Question {q.question_number} too long, truncating")
                q.question_text = q.question_text[:rules.max_question_length]
            
            # Check forbidden keywords
            contains_forbidden = False
            for keyword in rules.forbidden_keywords:
                if keyword.lower() in q.question_text.lower():
                    logger.warning(f"Question {q.question_number} contains forbidden keyword '{keyword}', skipping")
                    contains_forbidden = True
                    break
            
            if contains_forbidden:
                continue
            
            validated.append(q)
        
        # Check total count
        if len(validated) < rules.min_questions:
            logger.warning(f"Only {len(validated)} questions found, expected at least {rules.min_questions}")
        elif len(validated) > rules.max_questions:
            logger.warning(f"{len(validated)} questions found, expected at most {rules.max_questions}")
            validated = validated[:rules.max_questions]
        
        return validated
