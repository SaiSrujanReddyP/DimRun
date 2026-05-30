from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator, ValidationError
from typing import List, Union, Any, Optional
import json
import logging
import os

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    # RunPod Configuration
    runpod_api_key: str = ""
    runpod_pod_id: str = ""
    runpod_ssh_host: str = "ssh.runpod.io"
    runpod_ssh_port: int = 22
    runpod_ssh_user: str = "root"
    runpod_ssh_key_path: str = ""
    
    # Application Configuration
    upload_dir: str = "./uploads"  # Local temporary storage
    results_dir: str = "./results"  # Local results storage
    max_upload_size: int = 5368709120  # 5GB
    
    # Use str type to prevent automatic JSON parsing, then convert in validator
    allowed_extensions: Union[str, List[str]] = [".zip"]
    cors_origins: Union[str, List[str]] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # RunPod Workspace Paths
    runpod_workspace: str = "/workspace"
    runpod_uploads_dir: str = "/workspace/uploads"  # Where uploads are stored on RunPod
    runpod_images_dir: str = "/workspace/images"
    runpod_yaml_dir: str = "/workspace/yaml"
    runpod_runs_dir: str = "/workspace/runs"
    
    # Clerk Authentication (Optional - for JWT verification)
    clerk_secret_key: Optional[str] = None
    clerk_publishable_key: Optional[str] = None
    
    # AWS S3 Configuration (Optional - for cloud storage)
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: str = "us-east-1"
    s3_bucket_name: Optional[str] = None
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding='utf-8',
        case_sensitive=False,
        # Don't try to parse JSON automatically for these fields
        env_parse_none_str=None,
    )
    
    @field_validator('allowed_extensions', mode='before')
    @classmethod
    def parse_allowed_extensions(cls, v: Any) -> List[str]:
        """Parse allowed_extensions from various formats"""
        if isinstance(v, list):
            return v
        
        if isinstance(v, str):
            v = v.strip()
            
            # Empty string - use default
            if not v:
                return [".zip"]
            
            # Try JSON parsing first
            if v.startswith('['):
                try:
                    parsed = json.loads(v)
                    if isinstance(parsed, list):
                        return parsed
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse allowed_extensions as JSON: {v}")
            
            # Try comma-separated values
            if ',' in v:
                extensions = [ext.strip() for ext in v.split(',') if ext.strip()]
                # Add dot prefix if missing
                return [ext if ext.startswith('.') else f'.{ext}' for ext in extensions]
            
            # Single value
            ext = v.strip()
            return [ext if ext.startswith('.') else f'.{ext}']
        
        # Return default if parsing fails
        logger.warning(f"Using default allowed_extensions, could not parse: {v}")
        return [".zip"]
    
    @field_validator('cors_origins', mode='before')
    @classmethod
    def parse_cors_origins(cls, v: Any) -> List[str]:
        """Parse cors_origins from various formats"""
        if isinstance(v, list):
            return v
        
        if isinstance(v, str):
            v = v.strip()
            
            # Empty string - use default
            if not v:
                return ["http://localhost:3000", "http://127.0.0.1:3000"]
            
            # Try JSON parsing first
            if v.startswith('['):
                try:
                    parsed = json.loads(v)
                    if isinstance(parsed, list):
                        return parsed
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse cors_origins as JSON: {v}")
            
            # Try comma-separated values
            if ',' in v:
                origins = [origin.strip() for origin in v.split(',') if origin.strip()]
                return origins
            
            # Single value
            return [v.strip()]
        
        # Return default if parsing fails
        logger.warning(f"Using default cors_origins, could not parse: {v}")
        return ["http://localhost:3000", "http://127.0.0.1:3000"]


# Initialize settings with comprehensive error handling
def load_settings() -> Settings:
    """Load settings with error handling"""
    try:
        # Check if .env file exists
        if not os.path.exists(".env"):
            logger.warning(".env file not found. Using defaults.")
            logger.info("You can create one from .env.example: cp .env.example .env")
            return Settings(_env_file=None)
        
        # Try to load settings
        settings = Settings()
        logger.info("Settings loaded successfully")
        return settings
        
    except ValidationError as e:
        logger.error(f"Failed to load settings: {e}")
        logger.warning("Using default settings. Please check your .env file format.")
        logger.info("List variables should use JSON format: ALLOWED_EXTENSIONS=[\".zip\"]")
        logger.info("Or comma-separated: ALLOWED_EXTENSIONS=.zip,.tar.gz")
        
        # Return settings with defaults, don't load from .env
        return Settings(_env_file=None)
    
    except Exception as e:
        logger.error(f"Unexpected error loading settings: {e}")
        logger.warning("Using default settings")
        return Settings(_env_file=None)


settings = load_settings()
