export enum PipelineType {
  SUPERPOINT_LIGHTGLUE = 'superpoint+lightglue',
  KEYNETAFFNETHARDNET_KORNIA = 'keynetaffnethardnet+kornia_matcher',
  ROMA = 'roma',
  LOFTR = 'loftr',
  DISK_LIGHTGLUE = 'disk+lightglue',
}

export enum StrategyType {
  MATCHING_LOWRES = 'matching_lowres',
  BRUTEFORCE = 'bruteforce',
  SEQUENTIAL = 'sequential',
  RETRIEVAL = 'retrieval',
}

export enum QualityType {
  LOW = 'low',
  MEDIUM = 'medium',
  HIGH = 'high',
  HIGHEST = 'highest',
}

export enum RunStatus {
  PENDING = 'pending',
  UPLOADING = 'uploading',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
}

export interface PipelineConfig {
  pipeline: PipelineType
  strategy: StrategyType
  quality: QualityType
  overlap?: number
  tiling: boolean
  camera_options?: string
}

export interface RunRequest {
  config: PipelineConfig
  dataset_name?: string
}

export interface RunInfo {
  run_id: string
  status: RunStatus
  config: PipelineConfig
  dataset_name?: string
  created_at: string
  completed_at?: string
  error_message?: string
  result_path?: string
}

export interface LogMessage {
  type?: string
  status?: string
  message: string
  error?: string
  download_url?: string
}

export enum SetupStatus {
  NOT_STARTED = 'not_started',
  IN_PROGRESS = 'in_progress',
  COMPLETED = 'completed',
  FAILED = 'failed',
}

export interface SetupCheckResponse {
  dim_installed: boolean
  workspace_ready: boolean
  gpu_available: boolean
  message: string
}
