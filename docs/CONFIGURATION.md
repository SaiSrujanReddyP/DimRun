# Configuration Guide

## Overview

The Deep Image Matching Pipeline Runner uses environment variables for configuration. This guide explains how to properly configure the application.

## Environment Files

### Backend Configuration
- **File**: `backend/.env`
- **Example**: `backend/.env.example`

### Frontend Configuration
- **File**: `frontend/.env.local`
- **Example**: `frontend/.env.local.example`

## Configuration Format

### List-Type Variables

List-type variables (like `ALLOWED_EXTENSIONS` and `CORS_ORIGINS`) support multiple formats:

#### Option 1: JSON Array (Recommended)
```bash
ALLOWED_EXTENSIONS=[".zip",".tar.gz"]
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]
```

#### Option 2: Comma-Separated
```bash
ALLOWED_EXTENSIONS=.zip,.tar.gz
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

#### Option 3: Single Value
```bash
ALLOWED_EXTENSIONS=.zip
CORS_ORIGINS=http://localhost:3000
```

### Common Mistakes

❌ **Wrong**:
```bash
ALLOWED_EXTENSIONS=jpg,png,jpeg  # Missing dots
CORS_ORIGINS=[http://localhost:3000]  # Missing quotes in JSON
ALLOWED_EXTENSIONS=  # Empty value (will use defaults)
```

✅ **Correct**:
```bash
ALLOWED_EXTENSIONS=[".jpg",".png",".jpeg"]
CORS_ORIGINS=["http://localhost:3000"]
ALLOWED_EXTENSIONS=.zip  # Single value is fine
```

## Backend Configuration

### Required Fields

```bash
# RunPod SSH Configuration (Required)
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22
RUNPOD_SSH_USER=root
```

### Optional Fields

```bash
# RunPod API (Optional)
RUNPOD_API_KEY=your_api_key
RUNPOD_POD_ID=your_pod_id

# SSH Key (Recommended)
RUNPOD_SSH_KEY_PATH=/path/to/ssh/key

# Application Settings
UPLOAD_DIR=./uploads
RESULTS_DIR=./results
MAX_UPLOAD_SIZE=5368709120  # 5GB in bytes

# File Extensions (JSON array or comma-separated)
ALLOWED_EXTENSIONS=[".zip"]

# CORS Origins (JSON array or comma-separated)
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]

# RunPod Workspace Paths
RUNPOD_WORKSPACE=/workspace
RUNPOD_IMAGES_DIR=/workspace/images
RUNPOD_YAML_DIR=/workspace/yaml
RUNPOD_RUNS_DIR=/workspace/runs
```

## Frontend Configuration

```bash
# API URLs
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

## Default Values

If configuration values are missing or invalid, the application uses these defaults:

```python
# Application
upload_dir = "./uploads"
results_dir = "./results"
max_upload_size = 5368709120  # 5GB
allowed_extensions = [".zip"]

# CORS
cors_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]

# RunPod
runpod_ssh_host = "ssh.runpod.io"
runpod_ssh_port = 22
runpod_ssh_user = "root"
runpod_workspace = "/workspace"
runpod_images_dir = "/workspace/images"
runpod_yaml_dir = "/workspace/yaml"
runpod_runs_dir = "/workspace/runs"
```

## Configuration Validation

### Automatic Validation

The backend automatically validates configuration on startup:

```
INFO: Validating configuration...
INFO: Configuration is valid
INFO: Upload directory: ./uploads
INFO: Results directory: ./results
INFO: Allowed extensions: ['.zip']
INFO: CORS origins: ['http://localhost:3000', 'http://127.0.0.1:3000']
```

If issues are detected:

```
WARNING: Configuration issues detected:
WARNING:   - Missing required field: RUNPOD_SSH_HOST
WARNING:   - Invalid format for ALLOWED_EXTENSIONS: 'jpg,png'
WARNING: Using defaults where possible.
```

### Manual Validation

Check configuration via API:

```bash
curl http://localhost:8000/api/config/validate
```

Response:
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

## Creating Configuration Files

### From Example Files

**Backend**:
```bash
cd backend
cp .env.example .env
# Edit .env with your settings
```

**Frontend**:
```bash
cd frontend
cp .env.local.example .env.local
# Edit .env.local with your settings
```

### Via API

Create `.env` from `.env.example`:

```bash
curl -X POST http://localhost:8000/api/config/create-env
```

## Troubleshooting

### Backend Won't Start

**Error**: `JSONDecodeError` for `allowed_extensions`

**Solution**: Fix the format in `.env`:
```bash
# Change from:
ALLOWED_EXTENSIONS=jpg,png

# To (JSON array):
ALLOWED_EXTENSIONS=[".jpg",".png"]

# Or (comma-separated with dots):
ALLOWED_EXTENSIONS=.jpg,.png
```

### CORS Errors

**Error**: CORS policy blocking requests

**Solution**: Add your frontend URL to `CORS_ORIGINS`:
```bash
CORS_ORIGINS=["http://localhost:3000","http://yourdomain.com"]
```

### Missing Configuration

**Error**: Required field missing

**Solution**: Add the required field to `.env`:
```bash
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22
RUNPOD_SSH_USER=root
```

### Invalid JSON Format

**Error**: Failed to parse JSON

**Solution**: Ensure proper JSON formatting:
```bash
# Wrong:
CORS_ORIGINS=[http://localhost:3000]

# Correct:
CORS_ORIGINS=["http://localhost:3000"]
```

## Best Practices

### 1. Use JSON Format for Lists
```bash
ALLOWED_EXTENSIONS=[".zip",".tar.gz"]
```

### 2. Keep Secrets Secure
```bash
# Don't commit .env files
# Use environment-specific files
# Rotate credentials regularly
```

### 3. Document Custom Values
```bash
# Custom upload size for large datasets
MAX_UPLOAD_SIZE=10737418240  # 10GB
```

### 4. Validate After Changes
```bash
# Restart backend and check logs
# Or use validation endpoint
curl http://localhost:8000/api/config/validate
```

### 5. Use Example Files as Templates
```bash
# Always keep .env.example updated
# Use it as reference for new deployments
```

## Environment-Specific Configuration

### Development
```bash
CORS_ORIGINS=["http://localhost:3000"]
MAX_UPLOAD_SIZE=1073741824  # 1GB
```

### Production
```bash
CORS_ORIGINS=["https://yourdomain.com"]
MAX_UPLOAD_SIZE=5368709120  # 5GB
```

### Testing
```bash
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]
MAX_UPLOAD_SIZE=104857600  # 100MB
```

## Configuration API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/config/validate` | Validate configuration |
| POST | `/api/config/create-env` | Create .env from example |

## Summary

- ✅ Use JSON format for list variables (recommended)
- ✅ Comma-separated format also supported
- ✅ Application uses safe defaults if values missing
- ✅ Automatic validation on startup
- ✅ Manual validation via API
- ✅ Helpful error messages guide fixes
- ✅ No crashes from invalid configuration

The configuration system is designed to be forgiving and helpful, guiding you to correct any issues rather than crashing.
