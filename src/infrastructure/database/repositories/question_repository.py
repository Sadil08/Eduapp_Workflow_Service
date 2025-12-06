"""Question repository implementation."""

from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import QuestionModel
from src.domain.entities.question import Question
from src.domain.value_objects import QuestionType
from src.shared.logger import setup_logger

logger = setup_logger(__name__)


class QuestionRepository:
    """Repository for Question operations."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, question: Question) -> Question:
        """Create a new question."""
        model = QuestionModel(
            id=question.id,
            document_id=question.document_id,
            question_number=question.question_number,
            question_text=question.question_text,
            question_type=question.question_type.value,
            correct_answer=question.correct_answer,
            answer_source=question.answer_source,
            alternative_answers=question.alternative_answers,
            marks=question.marks,
            partial_credit_criteria=question.partial_credit_criteria,
            confidence_score=question.confidence_score,
            requires_review=question.requires_review,
            position_in_document=question.position_in_document,
            page_number=question.page_number,
            metadata=question.metadata
        )
        
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        
        logger.info(f"Created question: {model.id}")
        return self._model_to_entity(model)
    
    async def get_by_id(self, question_id: str) -> Optional[Question]:
        """Get question by ID."""
        result = await self.session.execute(
            select(QuestionModel).where(QuestionModel.id == question_id)
        )
        model = result.scalar_one_or_none()
        
        if model:
            return self._model_to_entity(model)
        return None
    
    async def get_by_document_id(self, document_id: str) -> List[Question]:
        """Get all questions for a document."""
        result = await self.session.execute(
            select(QuestionModel)
            .where(QuestionModel.document_id == document_id)
            .order_by(QuestionModel.position_in_document)
        )
        models = result.scalars().all()
        
        return [self._model_to_entity(model) for model in models]
    
    async def update(self, question: Question) -> Question:
        """Update existing question."""
        result = await self.session.execute(
            select(QuestionModel).where(QuestionModel.id == question.id)
        )
        model = result.scalar_one_or_none()
        
        if not model:
            raise ValueError(f"Question not found: {question.id}")
        
        # Update fields
        model.question_text = question.question_text
        model.question_type = question.question_type.value
        model.correct_answer = question.correct_answer
        model.marks = question.marks
        model.confidence_score = question.confidence_score
        model.requires_review = question.requires_review
        model.metadata = question.metadata
        
        await self.session.flush()
        await self.session.refresh(model)
        
        logger.info(f"Updated question: {model.id}")
        return self._model_to_entity(model)
    
    async def delete(self, question_id: str) -> bool:
        """Delete question."""
        result = await self.session.execute(
            select(QuestionModel).where(QuestionModel.id == question_id)
        )
        model = result.scalar_one_or_none()
        
        if model:
            await self.session.delete(model)
            logger.info(f"Deleted question: {question_id}")
            return True
        return False
    
    def _model_to_entity(self, model: QuestionModel) -> Question:
        """Convert database model to domain entity."""
        return Question(
            id=str(model.id),
            document_id=str(model.document_id) if model.document_id else None,
            question_number=model.question_number or "",
            question_text=model.question_text,
            question_type=QuestionType(model.question_type) if model.question_type else QuestionType.SHORT_ANSWER,
            correct_answer=model.correct_answer,
            answer_source=model.answer_source or "unknown",
            alternative_answers=model.alternative_answers or [],
            marks=model.marks or 0,
            partial_credit_criteria=model.partial_credit_criteria or [],
            confidence_score=model.confidence_score or 0.0,
            requires_review=model.requires_review or False,
            position_in_document=model.position_in_document or 0,
            page_number=model.page_number,
            metadata=model.metadata or {},
            created_at=model.created_at
        )
