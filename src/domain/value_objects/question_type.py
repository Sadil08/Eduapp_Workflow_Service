"""Value objects for question types."""

from enum import Enum


class QuestionType(str, Enum):
    """Types of questions that can be extracted."""
    
    MCQ = "MCQ"
    SHORT_ANSWER = "SHORT_ANSWER"
    ESSAY = "ESSAY"
    TRUE_FALSE = "TRUE_FALSE"
    FILL_IN_BLANK = "FILL_IN_BLANK"
    MATCHING = "MATCHING"
    NUMERICAL = "NUMERICAL"
    
    def __str__(self) -> str:
        return self.value
