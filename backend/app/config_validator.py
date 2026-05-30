"""
Configuration validator and helper utilities
"""
import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)


class ConfigValidator:
    """Validates and helps fix configuration issues"""
    
    REQUIRED_FIELDS = [
        "RUNPOD_SSH_HOST",
        "RUNPOD_SSH_PORT",
        "RUNPOD_SSH_USER",
    ]
    
    OPTIONAL_FIELDS = [
        "RUNPOD_API_KEY",
        "RUNPOD_POD_ID",
        "RUNPOD_SSH_KEY_PATH",
        "UPLOAD_DIR",
        "RESULTS_DIR",
        "MAX_UPLOAD_SIZE",
        "ALLOWED_EXTENSIONS",
        "CORS_ORIGINS",
    ]
    
    LIST_FIELDS = [
        "ALLOWED_EXTENSIONS",
        "CORS_ORIGINS",
    ]
    
    @staticmethod
    def check_env_file(env_path: str = ".env") -> Tuple[bool, List[str]]:
        """
        Check if .env file exists and is valid
        
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        # Check if file exists
        if not os.path.exists(env_path):
            issues.append(f"Environment file '{env_path}' not found")
            return False, issues
        
        # Read and parse .env file
        env_vars = {}
        try:
            with open(env_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    
                    # Skip comments and empty lines
                    if not line or line.startswith('#'):
                        continue
                    
                    # Parse key=value
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        env_vars[key] = value
                    else:
                        issues.append(f"Line {line_num}: Invalid format (missing '=')")
        
        except Exception as e:
            issues.append(f"Failed to read .env file: {e}")
            return False, issues
        
        # Check required fields
        for field in ConfigValidator.REQUIRED_FIELDS:
            if field not in env_vars or not env_vars[field]:
                issues.append(f"Missing required field: {field}")
        
        # Validate list fields
        for field in ConfigValidator.LIST_FIELDS:
            if field in env_vars:
                value = env_vars[field]
                if not ConfigValidator.validate_list_field(field, value):
                    issues.append(
                        f"Invalid format for {field}: '{value}'. "
                        f"Use JSON array like [\".zip\"] or comma-separated like .zip,.tar.gz"
                    )
        
        is_valid = len(issues) == 0
        return is_valid, issues
    
    @staticmethod
    def validate_list_field(field_name: str, value: str) -> bool:
        """Validate if a list field has correct format"""
        if not value or not value.strip():
            return True  # Empty is okay, will use defaults
        
        value = value.strip()
        
        # Check JSON format
        if value.startswith('['):
            try:
                parsed = json.loads(value)
                return isinstance(parsed, list)
            except json.JSONDecodeError:
                return False
        
        # Comma-separated is also valid
        if ',' in value or value:
            return True
        
        return False
    
    @staticmethod
    def create_default_env(env_path: str = ".env", example_path: str = ".env.example"):
        """Create .env file from .env.example"""
        try:
            if os.path.exists(example_path):
                with open(example_path, 'r') as src:
                    content = src.read()
                
                with open(env_path, 'w') as dst:
                    dst.write(content)
                
                logger.info(f"Created {env_path} from {example_path}")
                return True
            else:
                logger.error(f"Example file {example_path} not found")
                return False
        
        except Exception as e:
            logger.error(f"Failed to create .env file: {e}")
            return False
    
    @staticmethod
    def get_validation_report() -> Dict:
        """Get a comprehensive validation report"""
        is_valid, issues = ConfigValidator.check_env_file()
        
        return {
            "valid": is_valid,
            "issues": issues,
            "env_file_exists": os.path.exists(".env"),
            "example_file_exists": os.path.exists(".env.example"),
            "required_fields": ConfigValidator.REQUIRED_FIELDS,
            "optional_fields": ConfigValidator.OPTIONAL_FIELDS,
        }
    
    @staticmethod
    def fix_list_field_format(value: str) -> str:
        """Convert various formats to JSON array format"""
        if not value or not value.strip():
            return "[]"
        
        value = value.strip()
        
        # Already JSON format
        if value.startswith('['):
            try:
                json.loads(value)
                return value
            except json.JSONDecodeError:
                pass
        
        # Convert comma-separated to JSON
        if ',' in value:
            items = [item.strip() for item in value.split(',') if item.strip()]
            return json.dumps(items)
        
        # Single value to JSON array
        return json.dumps([value])


def validate_config_on_startup():
    """Validate configuration on application startup"""
    logger.info("Validating configuration...")
    
    is_valid, issues = ConfigValidator.check_env_file()
    
    if not is_valid:
        logger.warning("Configuration issues detected:")
        for issue in issues:
            logger.warning(f"  - {issue}")
        
        if not os.path.exists(".env"):
            logger.info("Attempting to create .env from .env.example...")
            if ConfigValidator.create_default_env():
                logger.info("Created .env file. Please update it with your settings.")
            else:
                logger.error("Failed to create .env file")
    else:
        logger.info("Configuration is valid")
    
    return is_valid, issues
