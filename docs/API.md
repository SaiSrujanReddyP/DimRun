# API Documentation

## Base URL
```
http://localhost:8000/api
```

## Endpoints

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "runpod_connected": true,
  "gpu_available": true,
  "message": "Connected to RunPod. GPU: NVIDIA RTX 4090"
}
```

### Upload Dataset
```http
POST /upload
Content-Type: multipart/form-data
```

**Request:**
- `file`: ZIP file containing images

**Response:**
```json
{
  "run_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "File uploaded successfully",
  "created_at": "2024-01-15T10:30:00"
}
```

### Start Pipeline Run
```http
POST /run/{run_id}
Content-Type: application/json
```

**Request Body:**
```json
{
  "config": {
    "pipeline": "superpoint+lightglue",
    "strategy": "matching_lowres",
    "quality": "medium",
    "overlap": 5,
    "tiling": false
  },
  "dataset_name": "my_dataset"
}
```

**Response:**
```json
{
  "run_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Run queued for execution",
  "created_at": "2024-01-15T10:30:00"
}
```

### List All Runs
```http
GET /runs
```

**Response:**
```json
[
  {
    "run_id": "550e8400-e29b-41d4-a716-446655440000",
    "status": "completed",
    "config": {...},
    "dataset_name": "my_dataset",
    "created_at": "2024-01-15T10:30:00",
    "completed_at": "2024-01-15T10:45:00",
    "result_path": "/download/550e8400-e29b-41d4-a716-446655440000"
  }
]
```

### Get Run Details
```http
GET /runs/{run_id}
```

**Response:**
```json
{
  "run_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "config": {...},
  "dataset_name": "my_dataset",
  "created_at": "2024-01-15T10:30:00",
  "completed_at": "2024-01-15T10:45:00",
  "result_path": "/download/550e8400-e29b-41d4-a716-446655440000"
}
```

### Download Results
```http
GET /download/{run_id}
```

**Response:**
- Content-Type: application/gzip
- File: results_{run_id}.tar.gz

### WebSocket - Log Stream
```
WS /ws/logs/{run_id}
```

**Messages:**
```json
{
  "type": "log",
  "message": "Processing image 1/100..."
}
```

```json
{
  "status": "completed",
  "message": "Pipeline completed successfully!",
  "download_url": "/download/550e8400-e29b-41d4-a716-446655440000"
}
```

## Pipeline Configuration

### Pipeline Types
- `superpoint+lightglue`
- `keynetaffnethardnet+kornia_matcher`
- `roma`
- `loftr`
- `disk+lightglue`

### Strategy Types
- `matching_lowres`: Match using low-resolution images first
- `bruteforce`: Match all image pairs
- `sequential`: Match sequential images (requires overlap parameter)
- `retrieval`: Use image retrieval for matching

### Quality Types
- `low`: Fast processing, lower accuracy
- `medium`: Balanced speed and accuracy
- `high`: Slower processing, higher accuracy
- `highest`: Maximum accuracy, slowest processing

### Run Status
- `pending`: Waiting to start
- `uploading`: Uploading files to RunPod
- `processing`: Pipeline is running
- `completed`: Successfully completed
- `failed`: Execution failed
- `cancelled`: User cancelled


## Environment Setup Endpoints

### Check Environment Status
```http
GET /api/setup/check
```

**Response:**
```json
{
  "dim_installed": true,
  "workspace_ready": true,
  "gpu_available": true,
  "message": "Environment status retrieved successfully"
}
```

### Start Environment Setup
```http
POST /api/setup/install?reinstall=false
```

**Query Parameters:**
- `reinstall` (optional): Set to `true` to force reinstall

**Response:**
```json
{
  "status": "in_progress",
  "message": "Setup started. Connect to WebSocket for logs.",
  "dim_installed": false,
  "workspace_ready": false
}
```

### WebSocket - Setup Logs
```
WS /api/ws/setup?reinstall=false
```

**Query Parameters:**
- `reinstall` (optional): Set to `true` to force reinstall

**Messages:**

Log message:
```json
{
  "type": "log",
  "message": "Installing Deep Image Matching..."
}
```

Status update:
```json
{
  "status": "starting",
  "message": "Starting environment setup..."
}
```

Completion:
```json
{
  "status": "completed",
  "message": "Environment setup completed successfully!",
  "dim_installed": true,
  "workspace_ready": true,
  "gpu_available": true
}
```

Error:
```json
{
  "status": "failed",
  "error": "Connection timeout"
}
```

## Setup Status Values

- `not_started`: Setup has not been initiated
- `in_progress`: Setup is currently running
- `completed`: Setup completed successfully
- `failed`: Setup failed with errors


## Configuration Endpoints

### Validate Configuration
```http
GET /api/config/validate
```

**Response:**
```json
{
  "valid": true,
  "issues": [],
  "env_file_exists": true,
  "example_file_exists": true,
  "current_settings": {
    "allowed_extensions": [".zip"],
    "cors_origins": ["http://localhost:3000"],
    "upload_dir": "./uploads",
    "results_dir": "./results"
  }
}
```

### Create Environment File
```http
POST /api/config/create-env
```

**Response:**
```json
{
  "success": true,
  "message": ".env file created from .env.example. Please update it with your settings."
}
```

**Error Response (if .env already exists):**
```json
{
  "detail": ".env file already exists. Delete it first if you want to recreate it."
}
```
