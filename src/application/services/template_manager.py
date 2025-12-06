"""Template Manager - loads and manages exam templates."""

import json
from pathlib import Path
from typing import Dict, Optional, List
from dataclasses import dataclass

from src.application.schemas.exam_template import ExamTemplate
from src.shared.logger import setup_logger

logger = setup_logger(__name__)


@dataclass
class TemplateMatch:
    """Result of template matching."""
    template: ExamTemplate
    confidence: float
    matched_fields: Dict[str, str]


class TemplateManager:
    """
    Manages exam templates and template matching.
    
    Responsibilities:
    - Load templates from JSON files
    - Match uploaded documents to templates
    - Provide template-specific extraction rules
    """
    
    def __init__(self, templates_dir: Path = None):
        """
        Initialize template manager.
        
        Args:
            templates_dir: Directory containing template JSON files
        """
        if templates_dir is None:
            # Default to exam_templates/ in project root
            templates_dir = Path(__file__).parent.parent.parent.parent / "exam_templates"
        
        self.templates_dir = Path(templates_dir)
        self.templates: Dict[str, ExamTemplate] = {}
        
        logger.info(f"Initializing TemplateManager with directory: {self.templates_dir}")
    
    def load_all_templates(self) -> int:
        """
        Load all templates from the templates directory.
        
        Returns:
            Number of templates loaded
        """
        if not self.templates_dir.exists():
            logger.warning(f"Templates directory not found: {self.templates_dir}")
            return 0
        
        count = 0
        for template_file in self.templates_dir.rglob("*.json"):
            try:
                template = self.load_template(template_file)
                template_id = self._generate_template_id(template)
                self.templates[template_id] = template
                count += 1
                logger.info(f"Loaded template: {template_id}")
            except Exception as e:
                logger.error(f"Failed to load template {template_file}: {e}")
        
        logger.info(f"Loaded {count} templates")
        return count
    
    def load_template(self, template_path: Path) -> ExamTemplate:
        """
        Load a single template from JSON file.
        
        Args:
            template_path: Path to template JSON file
            
        Returns:
            ExamTemplate instance
        """
        with open(template_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return ExamTemplate(**data)
    
    def get_template(
        self,
        exam_board: str,
        subject_code: str,
        paper_number: str
    ) -> Optional[ExamTemplate]:
        """
        Get template by exact match.
        
        Args:
            exam_board: Exam board name
            subject_code: Subject code (e.g., '9697')
            paper_number: Paper number (e.g., '1')
            
        Returns:
            ExamTemplate if found, None otherwise
        """
        # Normalize exam_board like the ID generator does
        board = exam_board.lower().replace(" ", "_")
        template_id = f"{board}_{subject_code}_p{paper_number}"
        return self.templates.get(template_id)
    
    def find_matching_template(
        self,
        exam_board: Optional[str] = None,
        subject_code: Optional[str] = None,
        paper_number: Optional[str] = None,
        text_content: Optional[str] = None
    ) -> Optional[TemplateMatch]:
        """
        Find best matching template based on available metadata.
        
        Args:
            exam_board: Exam board name (if known)
            subject_code: Subject code (if known)
            paper_number: Paper number (if known)
            text_content: Extracted text content for fuzzy matching
            
        Returns:
            TemplateMatch with best match, or None
        """
        candidates: List[TemplateMatch] = []
        
        for template_id, template in self.templates.items():
            confidence = 0.0
            matched = {}
            
            # Exact matches
            if exam_board and template.exam_board.lower() == exam_board.lower():
                confidence += 0.4
                matched['exam_board'] = exam_board
            
            if subject_code and template.subject_code == subject_code:
                confidence += 0.4
                matched['subject_code'] = subject_code
            
            if paper_number and template.paper_number == paper_number:
                confidence += 0.2
                matched['paper_number'] = paper_number
            
            # Fuzzy match on text content
            if text_content and confidence < 1.0:
                # Look for subject code in text
                if template.subject_code in text_content:
                    confidence += 0.1
                
                # Look for paper number
                if f"Paper {template.paper_number}" in text_content:
                    confidence += 0.1
            
            if confidence > 0:
                candidates.append(TemplateMatch(
                    template=template,
                    confidence=confidence,
                    matched_fields=matched
                ))
        
        if not candidates:
            return None
        
        # Return highest confidence match
        candidates.sort(key=lambda x: x.confidence, reverse=True)
        best_match = candidates[0]
        
        logger.info(f"Best template match: {self._generate_template_id(best_match.template)} "
                   f"(confidence: {best_match.confidence:.2f})")
        
        return best_match
    
    def list_templates(
        self,
        exam_board: Optional[str] = None,
        subject: Optional[str] = None
    ) -> List[ExamTemplate]:
        """
        List available templates with optional filtering.
        
        Args:
            exam_board: Filter by exam board
            subject: Filter by subject
            
        Returns:
            List of matching templates
        """
        templates = list(self.templates.values())
        
        if exam_board:
            templates = [t for t in templates if t.exam_board.lower() == exam_board.lower()]
        
        if subject:
            templates = [t for t in templates if subject.lower() in t.subject.lower()]
        
        return templates
    
    def validate_template(self, template: ExamTemplate) -> Dict[str, List[str]]:
        """
        Validate template configuration.
        
        Returns:
            Dictionary with 'errors' and 'warnings' lists
        """
        errors = []
        warnings = []
        
        # Required fields
        if not template.subject_code:
            errors.append("subject_code is required")
        
        if not template.paper_number:
            errors.append("paper_number is required")
        
        # Validation rules
        if template.validation_rules.min_questions > template.validation_rules.max_questions:
            errors.append("min_questions cannot be greater than max_questions")
        
        # AI prompt
        if not template.ai_prompt.system:
            warnings.append("system prompt is empty")
        
        if len(template.ai_prompt.few_shot_examples) == 0:
            warnings.append("no few-shot examples provided")
        
        return {
            "errors": errors,
            "warnings": warnings
        }
    
    def _generate_template_id(self, template: ExamTemplate) -> str:
        """Generate unique template ID."""
        board = template.exam_board.lower().replace(" ", "_")
        return f"{board}_{template.subject_code}_p{template.paper_number}"
