"""Process paper use case - orchestrates the complete workflow."""

from typing import Dict, Any, List, Optional
from pathlib import Path
import time

from src.domain.entities.document import Document
from src.domain.entities.question import Question
from src.domain.value_objects import ProcessingStatus, QuestionType
from src.infrastructure.ocr import HybridOCRService
from src.infrastructure.ai import GeminiService
from src.infrastructure.database.repositories import DocumentRepository, QuestionRepository
from src.application.services import TemplateManager, TemplateAwareExtractionService
from src.application.schemas import ExamTemplate
from src.shared.logger import setup_logger
from src.shared.exceptions import OCRError, AIServiceError
from src.shared.utils import generate_uuid

logger = setup_logger(__name__)


class ProcessPaperUseCase:
    """
    Use case for processing a complete paper document.
    
    Orchestrates the entire workflow:
    1. OCR extraction
    2. Document classification
    3. Question extraction
    4. Answer matching (if applicable)
    5. Storing results to database
    """
    
    def __init__(
        self,
        document_repo: DocumentRepository,
        question_repo: QuestionRepository,
        ocr_service: HybridOCRService,
        ai_service: GeminiService,
        template_manager: TemplateManager
    ):
        self.document_repo = document_repo
        self.question_repo = question_repo
        self.ocr_service = ocr_service
        self.ai_service = ai_service
        self.template_manager = template_manager
    
    async def execute(
        self,
        document: Document,
        file_path: Path,
        template: Optional[ExamTemplate] = None
    ) -> Dict[str, Any]:
        """
        Execute the complete paper processing workflow.
        
        Args:
            document: Document entity to process
            file_path: Path to the uploaded file
            template: Optional exam template for template-aware extraction
            
        Returns:
            Dictionary with processing results
        """
        start_time = time.time()
        
        try:
            logger.info(f"Starting processing for document: {document.id}")
            
            # Mark as processing
            document.mark_as_processing()
            await self.document_repo.update(document)
            
            # Step 1: OCR Extraction
            logger.info("Step 1: OCR text extraction")
            ocr_result = await self.ocr_service.extract_with_layout(file_path)
            text = ocr_result.get("text", "")
            
            if not text or len(text) < 10:
                raise ValueError("No text could be extracted from the document")
            
            # Step 2: Document Classification
            logger.info("Step 2: Document classification")
            classification = await self.ai_service.classify_document(text)
            
            document.document_type = classification.get("document_type", "unknown")
            document.has_questions = classification.get("has_questions", False)
            document.has_answers = classification.get("has_answers", False)
            
            # Step 3: Question Extraction (if document has questions)
            questions: List[Question] = []
            if document.has_questions:
                logger.info("Step 3: Question extraction")
                
                # Use template-aware extraction if template provided
                if template:
                    logger.info(f"Using template-aware extraction: {template.subject} Paper {template.paper_number}")
                    extraction_service = TemplateAwareExtractionService(
                        template_manager=self.template_manager,
                        ai_service=self.ai_service
                    )
                    questions = await extraction_service.extract_questions(
                        text=text,
                        template=template,
                        document_id=document.id
                    )
                else:
                    logger.info("Using generic extraction (no template)")
                    extracted_questions = await self.ai_service.extract_questions(text)
                    
                    for idx, q_data in enumerate(extracted_questions):
                        question = Question(
                            id=generate_uuid(),
                            document_id=document.id,
                            question_number=q_data.get("question_number", str(idx + 1)),
                            question_text=q_data.get("question_text", ""),
                            question_type=QuestionType(q_data.get("question_type", "SHORT_ANSWER")),
                            marks=q_data.get("marks", 0),
                            position_in_document=idx,
                            confidence_score=0.7,  # Lower confidence for generic
                            metadata={"extracted_from_ai": True, "generic_extraction": True}
                        )
                        questions.append(question)
                
                # Save all questions to database
                for question in questions:
                    await self.question_repo.create(question)
                
                logger.info(f"Extracted and saved {len(questions)} questions")
            
            # Mark as completed
            document.mark_as_completed()
            await self.document_repo.update(document)
            
            processing_time = int((time.time() - start_time) * 1000)
            
            result = {
                "success": True,
                "document_id": document.id,
                "document_type": document.document_type.value if hasattr(document.document_type, 'value') else document.document_type,
                "has_questions": document.has_questions,
                "has_answers": document.has_answers,
                "questions_extracted": len(questions),
                "processing_time_ms": processing_time,
                "ocr_stats": {
                    "text_length": len(text),
                    "blocks": ocr_result.get("total_blocks", 0),
                    "average_confidence": ocr_result.get("average_confidence", 0.0),
                },
                "questions": [
                    {
                        "id": str(q.id),
                        "number": q.question_number,
                        "text": q.question_text[:100] + "..." if len(q.question_text) > 100 else q.question_text,
                        "type": q.question_type.value,
                        "marks": q.marks,
                    }
                    for q in questions[:10]  # Return first 10 questions
                ]
            }
            
            logger.info(f"✅ Processing completed in {processing_time}ms")
            return result
            
        except (OCRError, AIServiceError) as e:
            logger.error(f"Processing failed: {e}")
            document.mark_as_failed(str(e))
            await self.document_repo.update(document)
            
            raise
        
        except Exception as e:
            logger.error(f"Unexpected error during processing: {e}")
            document.mark_as_failed(f"Unexpected error: {str(e)}")
            await self.document_repo.update(document)
            
            raise
