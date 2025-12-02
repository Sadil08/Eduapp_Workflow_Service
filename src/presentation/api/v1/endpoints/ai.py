"""AI testing endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.infrastructure.ai import GeminiService
from src.shared.logger import setup_logger
from src.shared.exceptions import AIServiceError

router = APIRouter(prefix="/ai", tags=["AI"])
logger = setup_logger(__name__)

# Initialize AI service
ai_service = GeminiService()


class ClassifyRequest(BaseModel):
    """Request model for document classification."""
    text: str


class ExtractQuestionsRequest(BaseModel):
    """Request model for question extraction."""
    text: str


class GenerateAnswerRequest(BaseModel):
    """Request model for answer generation."""
    question: str
    context: str = ""


@router.post("/classify-document")
async def classify_document(request: ClassifyRequest):
    """
    Classify document type using AI.
    
    Determines if document contains:
    - questions_only
    - marking_scheme
    - combined (both questions and answers)
    """
    try:
        logger.info("Classifying document")
        result = await ai_service.classify_document(request.text)
        
        return {
            "success": True,
            **result
        }
    
    except AIServiceError as e:
        logger.error(f"AI classification failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")


@router.post("/extract-questions")
async def extract_questions(request: ExtractQuestionsRequest):
    """
    Extract questions from document text using AI.
    
    Returns structured question data including:
    - Question number
    - Question text
    - Question type (MCQ, SHORT_ANSWER, etc.)
    - Marks
    """
    try:
        logger.info("Extracting questions")
        questions = await ai_service.extract_questions(request.text)
        
        return {
            "success": True,
            "questions": questions,
            "total_questions": len(questions)
        }
    
    except AIServiceError as e:
        logger.error(f"Question extraction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")


@router.post("/generate-answer")
async def generate_answer(request: GenerateAnswerRequest):
    """
    Generate answer for a question using AI.
    
    Useful when marking scheme is not available.
    """
    try:
        logger.info(f"Generating answer for question")
        result = await ai_service.generate_answer(request.question, request.context)
        
        return {
            "success": True,
            **result
        }
    
    except AIServiceError as e:
        logger.error(f"Answer generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
