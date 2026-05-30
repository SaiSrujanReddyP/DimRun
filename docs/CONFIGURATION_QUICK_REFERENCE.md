# Configuration Quick Reference

## 🚨 Common Error: JSONDecodeError

**Error Message**:
```
JSONDecodeError: Expecting value: line 1 column 1 (char 0)
Failed to load settings
```

**Cause**: Invalid format for list-type variables in `.env` file

**Quick Fix**:
```bash
# ❌ Wrong (causes crash):
ALLOWED_EXTENSIONS=jpg,png,jpeg
CORS_ORIGINS=http://localhost:3000

# ✅ Correct (any of these work):
ALLOWED_EXTENSIONS=[".jpg",".png",".jpeg"]  # JSON array (recommended)
ALLOWED_EXTENSIONS=.jpg,.png,.jpeg          # Comma-separated
ALLOWED_EXTENSIONS=.zip                     # Single value
```

## 📝 Supported Formats

### JSON Array (Recommended)
```bash
ALLOWED_EXTENSIONS=[".zip",".tar.gz"]
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]
```

### Comma-Separated
```bash
ALLOWED_EXTENSIONS=.zip,.tar.gz
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### Single Value
```bash
ALLOWED_EXTENSIONS=.zip
CORS_ORIGINS=http://localhost:3000
```

## 🔧 Quick Setup

### 1. Create .env File
```bash
cd backend
cp .env.example .env
```

### 2. Edit Required Fields
```bash
# Minimum required:
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22
RUNPOD_SSH_USER=root
```

### 3. Validate Configuration
```bash
# Start backend and check logs
uvicorn app.main:app --reload

# Or use API
curl http://localhost:8000/api/config/validate
```

## ✅ Validation Checklist

- [ ] `.env` file exists in `backend/` directory
- [ ] Required fields set: `RUNPOD_SSH_HOST`, `RUNPOD_SSH_PORT`, `RUNPOD_SSH_USER`
- [ ] List variables use correct format (JSON array or comma-separated)
- [ ] No empty values for required fields
- [ ] Backend starts without errors

## 🛠️ Troubleshooting

### Backend Won't Start

**Check logs**:
```bash
cd backend
uvicorn app.main:app --reload
# Look for "Configuration issues detected"
```

**Validate config**:
```bash
curl http://localhost:8000/api/config/validate
```

### Fix Invalid Format

**Option 1 - Manual**:
```bash
nano backend/.env
# Fix the format and save
```

**Option 2 - Recreate**:
```bash
cd backend
rm .env
cp .env.example .env
# Edit with your settings
```

**Option 3 - API**:
```bash
curl -X POST http://localhost:8000/api/config/create-env
```

## 📋 Complete Example

**backend/.env**:
```bash
# RunPod Configuration (Required)
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22222
RUNPOD_SSH_USER=root
RUNPOD_SSH_KEY_PATH=/home/user/.ssh/runpod_key

# Application Settings (Optional - has defaults)
UPLOAD_DIR=./uploads
RESULTS_DIR=./results
MAX_UPLOAD_SIZE=5368709120

# List Variables (Use JSON format)
ALLOWED_EXTENSIONS=[".zip"]
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]

# RunPod Workspace (Optional - has defaults)
RUNPOD_WORKSPACE=/workspace
RUNPOD_IMAGES_DIR=/workspace/images
RUNPOD_YAML_DIR=/workspace/yaml
RUNPOD_RUNS_DIR=/workspace/runs
```

## 🎯 Default Values

If not specified, these defaults are used:

```python
upload_dir = "./uploads"
results_dir = "./results"
max_upload_size = 5368709120  # 5GB
allowed_extensions = [".zip"]
cors_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
runpod_ssh_host = "ssh.runpod.io"
runpod_ssh_port = 22
runpod_ssh_user = "root"
```

## 🔍 Validation API

### Check Configuration
```bash
curl http://localhost:8000/api/config/validate
```

**Response**:
```json
{
  "valid": true,
  "issues": [],
  "current_settings": {
    "allowed_extensions": [".zip"],
    "cors_origins": ["http://localhost:3000"]
  }
}
```

### Create .env File
```bash
curl -X POST http://localhost:8000/api/config/create-env
```

## 💡 Pro Tips

1. **Use JSON format** for list variables (most reliable)
2. **Always include dots** in file extensions: `.zip` not `zip`
3. **Quote URLs** in JSON arrays: `["http://..."]`
4. **Validate after changes** using the API endpoint
5. **Check startup logs** for validation warnings

## 📚 Full Documentation

- **[Configuration Guide](docs/CONFIGURATION.md)** - Complete guide
- **[Configuration Fix Summary](CONFIGURATION_FIX_SUMMARY.md)** - Detailed fix info
- **[API Reference](docs/API.md)** - API endpoints

## 🆘 Still Having Issues?

1. Check [Configuration Guide](docs/CONFIGURATION.md)
2. Review [Troubleshooting](QUICKSTART.md#troubleshooting)
3. Validate using API: `curl http://localhost:8000/api/config/validate`
4. Check backend logs for specific errors
5. Recreate .env from .env.example

---

**Quick Fix**: Use JSON array format for all list variables!
```bash
ALLOWED_EXTENSIONS=[".zip"]
CORS_ORIGINS=["http://localhost:3000"]
```
