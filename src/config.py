"""
Configuration management for Workflow Service.
Loads settings from environment variables with validation.
"""

from typing import List, Union
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = Field(default="workflow-service", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=False, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    
    # API
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8001, alias="API_PORT")
    api_prefix: str = Field(default="/api/v1", alias="API_PREFIX")
    cors_origins: Union[str, List[str]] = Field(
        default="http://localhost:3000,http://localhost:8080", 
        alias="CORS_ORIGINS"
    )
    
    # Database
    database_url: str = Field(..., alias="DATABASE_URL")
    database_pool_size: int = Field(default=20, alias="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=10, alias="DATABASE_MAX_OVERFLOW")
    
    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    
    # Database (moved here for asyncpg property)
    database_url: str = Field(
        default="postgresql://workflow:workflow@localhost:5432/workflow_db",
        alias="DATABASE_URL"
    )
    
    @property
    def async_database_url(self) -> str:
        """Get async database URL (replace postgresql with postgresql+asyncpg)."""
        return self.database_url.replace("postgresql://", "postgresql+asyncpg://")
    
    # RabbitMQ
    rabbitmq_url: str = Field(
        default="amqp://guest:guest@localhost:5672/", 
        alias="RABBITMQ_URL"
    )
    celery_broker_url: str = Field(
        default="amqp://guest:guest@localhost:5672/", 
        alias="CELERY_BROKER_URL"
    )
    celery_result_backend: str = Field(
        default="redis://localhost:6379/1", 
        alias="CELERY_RESULT_BACKEND"
    )
    
    # MinIO / S3
    minio_endpoint: str = Field(default="localhost:9000", alias="MINIO_ENDPOINT")
    minio_access_key: str = Field(default="minioadmin", alias="MINIO_ACCESS_KEY")
    minio_secret_key: str = Field(default="minioadmin", alias="MINIO_SECRET_KEY")
    minio_bucket_name: str = Field(default="workflow-documents", alias="MINIO_BUCKET_NAME")
    minio_secure: bool = Field(default=False, alias="MINIO_SECURE")
    
    # Google Gemini AI
    gemini_api_key: str = Field(..., alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.0-flash", alias="GEMINI_MODEL")
    gemini_max_tokens: int = Field(default=8192, alias="GEMINI_MAX_TOKENS")
    gemini_temperature: float = Field(default=0.7, alias="GEMINI_TEMPERATURE")
    
    # OCR Configuration
    paddle_ocr_use_gpu: bool = Field(default=False, alias="PADDLE_OCR_USE_GPU")
    paddle_ocr_lang: str = Field(default="en", alias="PADDLE_OCR_LANG")
    pix2text_model_dir: str = Field(default="./models/pix2text", alias="PIX2TEXT_MODEL_DIR")
    tesseract_cmd: str = Field(default="/usr/bin/tesseract", alias="TESSERACT_CMD")
    
    # Processing Configuration
    max_file_size_mb: int = Field(default=50, alias="MAX_FILE_SIZE_MB")
    allowed_extensions: Union[str, List[str]] = Field(
        default="pdf,jpg,jpeg,png", 
        alias="ALLOWED_EXTENSIONS"
    )
    max_concurrent_jobs: int = Field(default=5, alias="MAX_CONCURRENT_JOBS")
    job_timeout_seconds: int = Field(default=600, alias="JOB_TIMEOUT_SECONDS")
    
    # Main Backend Integration
    main_backend_url: str = Field(default="http://localhost:8080", alias="MAIN_BACKEND_URL")
    main_backend_api_key: str = Field(default="", alias="MAIN_BACKEND_API_KEY")
    jwt_secret_key: str = Field(..., alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    
    # Monitoring
    sentry_dsn: str = Field(default="", alias="SENTRY_DSN")
    prometheus_port: int = Field(default=9090, alias="PROMETHEUS_PORT")
    
    # Feature Flags
    enable_ai_answer_generation: bool = Field(default=True, alias="ENABLE_AI_ANSWER_GENERATION")
    enable_diagram_detection: bool = Field(default=True, alias="ENABLE_DIAGRAM_DETECTION")
    enable_auto_bundle_generation: bool = Field(default=True, alias="ENABLE_AUTO_BUNDLE_GENERATION")
    enable_metrics: bool = Field(default=True, alias="ENABLE_METRICS")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    @validator("cors_origins", pre=True)
    def parse_cors_origins(cls, v) -> List[str]:
        """Parse CORS origins from comma-separated string or list."""
        if isinstance(v, str):
            # Handle empty string
            if not v or v.strip() == "":
                return ["http://localhost:3000"]
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        elif isinstance(v, list):
            return v
        return [str(v)]
    
    @validator("allowed_extensions", pre=True)
    def parse_allowed_extensions(cls, v) -> List[str]:
        """Parse allowed extensions from comma-separated string or list."""
        if isinstance(v, str):
            # Handle empty string
            if not v or v.strip() == "":
                return ["pdf", "jpg", "jpeg", "png"]
            return [ext.strip() for ext in v.split(",") if ext.strip()]
        elif isinstance(v, list):
            return v
        return [str(v)]
    
    @property
    def max_file_size_bytes(self) -> int:
        """Get max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024


# Global settings instance
settings = Settings()
