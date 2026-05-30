from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime


class PipelineType(str, Enum):
    SUPERPOINT_LIGHTGLUE = "superpoint+lightglue"
    KEYNETAFFNETHARDNET_KORNIA = "keynetaffnethardnet+kornia_matcher"
    ROMA = "roma"
    LOFTR = "loftr"
    DISK_LIGHTGLUE = "disk+lightglue"


class StrategyType(str, Enum):
    MATCHING_LOWRES = "matching_lowres"
    BRUTEFORCE = "bruteforce"
    SEQUENTIAL = "sequential"
    RETRIEVAL = "retrieval"


class QualityType(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    HIGHEST = "highest"


class RunStatus(str, Enum):
    PENDING = "pending"
    UPLOADING = "uploading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class PipelineConfig(BaseModel):
    pipeline: PipelineType
    strategy: StrategyType
    quality: QualityType
    overlap: Optional[int] = Field(None, ge=1, le=20, description="Overlap for sequential strategy")
    tiling: bool = Field(False, description="Enable tiling for large images")
    camera_options: Optional[str] = Field(None, description="Path to camera options YAML")


class RunRequest(BaseModel):
    config: PipelineConfig
    dataset_name: Optional[str] = Field(None, description="Optional dataset identifier")


class RunResponse(BaseModel):
    run_id: str
    status: RunStatus
    message: str
    created_at: datetime


class RunInfo(BaseModel):
    run_id: str
    status: RunStatus
    config: PipelineConfig
    dataset_name: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    result_path: Optional[str]


class LogMessage(BaseModel):
    run_id: str
    timestamp: datetime
    level: str
    message: str


class HealthResponse(BaseModel):
    status: str
    runpod_connected: bool
    gpu_available: bool
    message: str


class SetupStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class SetupResponse(BaseModel):
    status: SetupStatus
    message: str
    dim_installed: bool
    workspace_ready: bool


class SetupCheckResponse(BaseModel):
    dim_installed: bool
    workspace_ready: bool
    gpu_available: bool
    message: str


# ============================================================================
# Pipeline Configuration Models
# ============================================================================

class PipelineInfo(BaseModel):
    """Pipeline metadata"""
    id: str
    name: str
    description: str
    extractor: str
    matcher: str
    recommended: bool = False


class StrategyInfo(BaseModel):
    """Matching strategy metadata"""
    id: str
    name: str
    description: str


class QualityInfo(BaseModel):
    """Quality option metadata"""
    id: str
    name: str
    description: str


class PipelineTemplate(BaseModel):
    """Pipeline YAML template"""
    pipeline_id: str
    config: dict
    yaml_str: str


class PipelineValidationResult(BaseModel):
    """Config validation result"""
    valid: bool
    errors: List[str] = []
    warnings: List[str] = []


class PipelineExecutionRequest(BaseModel):
    """Request to execute pipeline"""
    pipeline_id: str
    config: dict  # YAML config as dictionary
    strategy: str = "matching_lowres"
    quality: str = "medium"
    tiling: bool = False
    overlap: Optional[int] = None
