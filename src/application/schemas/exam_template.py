"""Exam template schema and models."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class QuestionTypeEnum(str, Enum):
    """Question types across different exam boards."""
    MCQ = "MCQ"
    STRUCTURED = "STRUCTURED"
    ESSAY = "ESSAY"
    SOURCE_ANALYSIS = "SOURCE_ANALYSIS"
    CALCULATION = "CALCULATION"
    SHORT_ANSWER = "SHORT_ANSWER"
    PRACTICAL = "PRACTICAL"
    PROGRAMMING = "PROGRAMMING"


class SectionConfig(BaseModel):
    """Configuration for an exam section."""
    name: str = Field(..., description="Section name (e.g., 'Section A', 'Part I')")
    description: str = Field(..., description="What this section tests")
    required: bool = Field(True, description="Whether this section is mandatory")
    questions_to_answer: int = Field(..., description="How many questions to answer")
    total_available: Optional[int] = Field(None, description="Total questions available if choice given")


class ExtractionPattern(BaseModel):
    """Regex patterns for extracting questions."""
    regex: str = Field(..., description="Regex pattern")
    examples: List[str] = Field(default_factory=list, description="Example matches")
    description: Optional[str] = Field(None, description="What this pattern matches")


class FewShotExample(BaseModel):
    """Few-shot learning example for AI."""
    input: str = Field(..., description="Example raw text")
    output: Dict[str, Any] = Field(..., description="Expected extracted question")


class AIPromptConfig(BaseModel):
    """AI prompt configuration."""
    system: str = Field(..., description="System prompt describing the exam")
    few_shot_examples: List[FewShotExample] = Field(default_factory=list)
    temperature: float = Field(0.3, description="AI temperature (lower = more deterministic)")
    max_tokens: int = Field(4000, description="Maximum tokens for response")


class ValidationRules(BaseModel):
    """Validation rules for extracted questions."""
    min_questions: int = Field(1, description="Minimum questions expected")
    max_questions: int = Field(50, description="Maximum questions expected")
    min_question_length: int = Field(10, description="Minimum characters per question")
    max_question_length: int = Field(1000, description="Maximum characters per question")
    must_contain_keywords: List[str] = Field(default_factory=list, description="Keywords that should appear")
    forbidden_keywords: List[str] = Field(default_factory=list, description="Keywords that shouldn't appear")
    allow_subsections: bool = Field(True, description="Whether questions can have sub-parts like 1(a), 1(b)")


class ExamTemplate(BaseModel):
    """Complete exam template configuration."""
    
    # Identity
    exam_board: str = Field(..., description="e.g., 'Cambridge International'")
    qualification: str = Field(..., description="e.g., 'AS/A-Level', 'IGCSE'")
    subject: str = Field(..., description="e.g., 'History', 'Mathematics'")
    subject_code: str = Field(..., description="e.g., '9697', '9709'")
    paper_number: str = Field(..., description="e.g., '1', '2', '3'")
    paper_name: str = Field(..., description="e.g., 'Pure Mathematics 1'")
    
    # Structure
    has_sections: bool = Field(False, description="Whether paper has named sections")
    sections: List[SectionConfig] = Field(default_factory=list, description="Section configurations")
    
    # Extraction Rules
    question_number_pattern: ExtractionPattern = Field(
        ...,
        description="Pattern for identifying question numbers"
    )
    marks_pattern: Optional[ExtractionPattern] = Field(
        None,
        description="Pattern for extracting marks/points"
    )
    ignore_patterns: List[str] = Field(
        default_factory=list,
        description="Regex patterns for text to ignore (instructions, headers)"
    )
    
    # Question Types
    allowed_question_types: List[QuestionTypeEnum] = Field(
        ...,
        description="Question types allowed in this paper"
    )
    default_question_type: QuestionTypeEnum = Field(
        QuestionTypeEnum.STRUCTURED,
        description="Default type if cannot be determined"
    )
    
    # AI Configuration
    ai_prompt: AIPromptConfig = Field(..., description="AI prompt configuration")
    
    # Validation
    validation_rules: ValidationRules = Field(..., description="Validation rules")
    
    # Metadata
    typical_duration_minutes: int = Field(..., description="Exam duration in minutes")
    total_marks: Optional[int] = Field(None, description="Total marks for paper")
    version: str = Field("1.0.0", description="Template version")
    created_by: str = Field("system", description="Who created this template")
    notes: Optional[str] = Field(None, description="Additional notes")
    
    class Config:
        use_enum_values = True
