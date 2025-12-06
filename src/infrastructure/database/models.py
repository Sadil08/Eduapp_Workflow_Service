"""Database models using SQLAlchemy ORM."""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey, JSON, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import uuid

Base = declarative_base()


class DocumentModel(Base):
    """Document table model."""
    
    __tablename__ = "uploaded_documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(BigInteger)
    mime_type = Column(String(100))
    file_hash = Column(String(64))
    
    document_type = Column(String(50), default="unknown")
    has_questions = Column(Boolean, default=False)
    has_answers = Column(Boolean, default=False)
    
    processing_status = Column(String(50), default="pending")
    error_message = Column(Text)
    
    uploaded_by = Column(BigInteger)  # User ID from main backend
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)
    
    extra_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    questions = relationship("QuestionModel", back_populates="document", cascade="all, delete-orphan")
    diagrams = relationship("DiagramModel", back_populates="document", cascade="all, delete-orphan")


class QuestionModel(Base):
    """Question table model."""
    
    __tablename__ = "extracted_questions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("uploaded_documents.id"))
    
    question_number = Column(String(50))
    question_text = Column(Text, nullable=False)
    question_type = Column(String(50), default="SHORT_ANSWER")
    
    correct_answer = Column(Text)
    answer_source = Column(String(50), default="unknown")
    alternative_answers = Column(JSON, default=list)
    
    marks = Column(Integer, default=0)
    partial_credit_criteria = Column(JSON, default=list)
    
    confidence_score = Column(Float, default=0.0)
    requires_review = Column(Boolean, default=False)
    
    position_in_document = Column(Integer, default=0)
    page_number = Column(Integer)
    
    extra_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    document = relationship("DocumentModel", back_populates="questions")
    diagrams = relationship("DiagramModel", back_populates="question")


class DiagramModel(Base):
    """Diagram table model."""
    
    __tablename__ = "extracted_diagrams"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question_id = Column(UUID(as_uuid=True), ForeignKey("extracted_questions.id"))
    document_id = Column(UUID(as_uuid=True), ForeignKey("uploaded_documents.id"))
    
    image_path = Column(String(500), nullable=False)
    image_url = Column(String(500))
    diagram_type = Column(String(50), default="unknown")
    
    ai_description = Column(Text)
    main_elements = Column(JSON, default=list)
    labels = Column(JSON, default=list)
    measurements = Column(JSON, default=list)
    
    bbox = Column(JSON)  # Bounding box
    confidence_score = Column(Float, default=0.0)
    
    extra_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    question = relationship("QuestionModel", back_populates="diagrams")
    document = relationship("DocumentModel", back_populates="diagrams")


class PaperModel(Base):
    """Paper table model."""
    
    __tablename__ = "generated_papers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    bundle_id = Column(UUID(as_uuid=True), ForeignKey("generated_bundles.id"))
    document_id = Column(UUID(as_uuid=True), ForeignKey("uploaded_documents.id"))
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    subject = Column(String(100))
    lesson = Column(String(100))
    exam_type = Column(String(50))
    paper_type = Column(String(50), default="PRACTICE")
    
    total_marks = Column(Integer, default=0)
    max_free_attempts = Column(Integer, default=2)
    question_count = Column(Integer, default=0)
    
    synced_to_main_db = Column(Boolean, default=False)
    main_db_paper_id = Column(BigInteger)
    
    extra_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    bundle = relationship("BundleModel", back_populates="papers")


class BundleModel(Base):
    """Bundle table model."""
    
    __tablename__ = "generated_bundles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    subject = Column(String(100))
    lesson = Column(String(100))
    exam_type = Column(String(50))
    is_past_paper = Column(Boolean, default=False)
    
    paper_count = Column(Integer, default=0)
    price = Column(String(20))  # Store as string to avoid decimal issues
    
    status = Column(String(50), default="draft")
    synced_to_main_db = Column(Boolean, default=False)
    main_db_bundle_id = Column(BigInteger)
    
    extra_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    papers = relationship("PaperModel", back_populates="bundle", cascade="all, delete-orphan")
