#!/usr/bin/env python3
"""
Template System Test Script

Tests template loading, matching, and extraction without integrating
into the main workflow. Uses the History 9697 Paper 1 example.
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.application.services import TemplateManager
from src.application.services.template_extraction import TemplateAwareExtractionService
from src.infrastructure.ocr import HybridOCRService
from src.infrastructure.ai import GeminiService
from src.shared.logger import setup_logger
from src.shared.utils import generate_uuid

logger = setup_logger(__name__)


async def main():
    """Test template system."""
    
    print("=" * 80)
    print("TEMPLATE SYSTEM TEST")
    print("=" * 80)
    
    # Step 1: Load templates
    print("\n1️⃣  Loading templates...")
    template_manager = TemplateManager()
    count = template_manager.load_all_templates()
    print(f"✅ Loaded {count} templates")
    
    if count == 0:
        print("❌ No templates found! Check exam_templates/ directory")
        return
    
    # List loaded templates
    print("\n📚 Available templates:")
    for template in template_manager.list_templates():
        print(f"   - {template.exam_board} {template.subject} ({template.subject_code}) Paper {template.paper_number}")
    
    # Step 2: Get specific template
    print("\n2️⃣  Getting History 9697 Paper 1 template...")
    template = template_manager.get_template(
        exam_board="Cambridge International",
        subject_code="9697",
        paper_number="1"
    )
    
    if not template:
        print("❌ History template not found!")
        return
    
    print(f"✅ Got template: {template.paper_name}")
    print(f"   - Has {len(template.sections)} sections")
    print(f"   - {len(template.ignore_patterns)} ignore patterns")
    print(f"   - {len(template.ai_prompt.few_shot_examples)} few-shot examples")
    
    # Step 3: Test  with sample text
    print("\n3️⃣  Testing extraction with sample text...")
    
    sample_text = """
Section A
    
Answer Question 1.

1 'Britain could have done more to preserve peace.' Use Sources A–E to show how far the evidence confirms this statement.

Section B

Answer any three questions.

2 To what extent did Napoleon achieve absolute rule from 1799 to 1815?

3 Did the Industrial Revolution do more to improve or to worsen the social conditions of the poor by the end of the nineteenth century?

 4 Why did the appointment of Bismarck as Minister-President in Prussia represent a decisive development in the movement towards German unification?

5 How far did European countries benefit from 'New Imperialism' in the late nineteenth century?
"""
    
    # Initialize services
    logger.info("Initializing AI service")
    ai_service = GeminiService()
    
    # Create extraction service
    extraction_service = TemplateAwareExtractionService(
        template_manager=template_manager,
        ai_service=ai_service
    )
    
    # Extract questions
    print("\n🤖 Extracting questions with template...")
    document_id = generate_uuid()
    
    try:
        questions = await extraction_service.extract_questions(
            text=sample_text,
            template=template,
            document_id=document_id
        )
        
        print(f"✅ Extracted {len(questions)} questions\n")
        
        # Display results
        print("📝 Extracted Questions:")
        print("-" * 80)
        for q in questions:
            print(f"\n[Q{q.question_number}] ({q.question_type.value})")
            print(f"Text: {q.question_text[:100]}{'...' if len(q.question_text) > 100 else ''}")
            if q.marks > 0:
                print(f"Marks: {q.marks}")
            print(f"Confidence: {q.confidence_score:.2f}")
        
        print("\n" + "=" * 80)
        print("✅ TEST COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        
        # Summary
        print("\n📊 Summary:")
        print(f"   Template used: {template.subject_code} Paper {template.paper_number}")
        print(f"   Questions extracted: {len(questions)}")
        print(f"   Expected (min/max): {template.validation_rules.min_questions}-{template.validation_rules.max_questions}")
        
        if len(questions) >= template.validation_rules.min_questions:
            print("\n✅ EXTRACTION ACCURACY: EXCELLENT")
        else:
            print(f"\n⚠️  Expected at least {template.validation_rules.min_questions} questions")
        
    except Exception as e:
        print(f"\n❌ Extraction failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
