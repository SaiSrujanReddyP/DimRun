# Complete Setup Guide

This guide walks you through setting up the Deep Image Matching Pipeline Runner from scratch.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [RunPod Setup](#runpod-setup)
3. [Backend Setup](#backend-setup)
4. [Frontend Setup](#frontend-setup)
5. [Testing](#testing)
6. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software
- **Python 3.9 or higher**
  ```bash
  python --version  # Should be 3.9+
  ```

- **Node.js 18 or higher**
  ```bash
  node --version  # Should be 18+
  npm --version
  ```

- **Git**
  ```bash
  git --version
  ```

### Optional (for Docker deployment)
- **Docker** and **Docker Compose**
  ```bash
  docker --version
  docker-compose --version
  ```

---

## RunPod Setup

### 1. Create RunPod Account
1. Go to https://runpod.io
2. Sign up for an account
3. Add payment method (GPU pods require credits)

### 2. Deploy GPU Pod
1. Click "Deploy" → "GPU Pod"
2. Select a GPU:
   - **Recommended**: RTX 4090, RTX 3090, or A100
   - **Minimum**: RTX 3060 (12GB VRAM)
3. Choose template:
   - Select "PyTorch" or "CUDA" template
   - Or use "RunPod Pytorch" template
4. Configure storage:
   - Container Disk: 50GB minimum
   - Volume Disk: 100GB recommended
5. Click "Deploy"

### 3. Install Deep Image Matching
Once your pod is running:

1. Open the pod's terminal (Web Terminal or SSH)
2. Install DIM:
   ```bash
   pip install deep-image-matching
   ```
3. Verify installation:
   ```bash
   python -m deep_image_matching --help
   ```

### 4. Set Up SSH Access

#### Option A: Using RunPod's SSH (Recommended)
1. In your pod dashboard, find "SSH over exposed TCP"
2. Note the connection details:
   ```
   Host: ssh.runpod.io
   Port: [your-port-number]
   User: root
   ```

#### Option B: Generate SSH Key Pair
If you don't have an SSH key:

**On Linux/Mac:**
```bash
ssh-keygen -t rsa -b 4096 -f ~/.ssh/runpod_key
```

**On Windows (PowerShell):**
```powershell
ssh-keygen -t rsa -b 4096 -f $env:USERPROFILE\.ssh\runpod_key
```

#### Add Public Key to RunPod
1. Copy your public key:
   ```bash
   cat ~/.ssh/runpod_key.pub
   ```
2. In RunPod pod settings, add the public key to "SSH Public Keys"

#### Test SSH Connection
```bash
ssh -i ~/.ssh/runpod_key -p [PORT] root@ssh.runpod.io
```

### 3. Prepare RunPod Workspace
Create necessary directories:
```bash
mkdir -p /workspace/images
mkdir -p /workspace/yaml
mkdir -p /workspace/runs
```

Create a basic camera configuration:
```bash
cat > /workspace/yaml/cameras.yaml << EOF
cameras:
  - camera_id: 0
    model: PINHOLE
    width: 4000
    height: 3000
    params: [2800, 2800, 2000, 1500]
EOF
```

**Note**: You can also use the "Setup Environment" button in the web UI to automate this entire process!

---

## Backend Setup

### 1. Clone Repository
```bash
git clone <your-repo-url>
cd dim-pipeline-runner
```

### 2. Create Virtual Environment
```bash
cd backend
python -m venv venv
```

### 3. Activate Virtual Environment

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment
```bash
cp .env.example .env
```

Edit `.env` with your RunPod details:
```env
# RunPod Configuration
RUNPOD_API_KEY=your_api_key_if_using_api
RUNPOD_POD_ID=your_pod_id
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22222  # Your pod's SSH port
RUNPOD_SSH_USER=root
RUNPOD_SSH_KEY_PATH=/path/to/.ssh/runpod_key

# Application Configuration
UPLOAD_DIR=./uploads
RESULTS_DIR=./results
MAX_UPLOAD_SIZE=5368709120  # 5GB

# CORS
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# RunPod Workspace Paths
RUNPOD_WORKSPACE=/workspace
RUNPOD_IMAGES_DIR=/workspace/images
RUNPOD_YAML_DIR=/workspace/yaml
RUNPOD_RUNS_DIR=/workspace/runs
```

### 6. Create Required Directories
```bash
mkdir -p uploads results
```

### 7. Test Backend
```bash
uvicorn app.main:app --reload
```

Visit http://localhost:8000 - you should see:
```json
{
  "name": "Deep Image Matching Pipeline Runner",
  "version": "1.0.0",
  "status": "running"
}
```

Visit http://localhost:8000/docs for API documentation.

---

## Frontend Setup

### 1. Navigate to Frontend Directory
```bash
cd ../frontend  # From backend directory
```

### 2. Install Dependencies
```bash
npm install
```

If you encounter errors, try:
```bash
npm install --legacy-peer-deps
```

### 3. Configure Environment
```bash
cp .env.local.example .env.local
```

Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

### 4. Start Development Server
```bash
npm run dev
```

Visit http://localhost:3000 - you should see the application UI.

---

## Testing

### Test Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
pytest
```

### Test RunPod Connection
1. Start the backend
2. Visit http://localhost:8000/api/health
3. Check the response:
   ```json
   {
     "status": "healthy",
     "runpod_connected": true,
     "gpu_available": true,
     "message": "Connected to RunPod. GPU: NVIDIA RTX 4090"
   }
   ```

### Test Full Pipeline
1. Open http://localhost:3000
2. Prepare a test ZIP file with images
3. Upload the ZIP file
4. Configure pipeline:
   - Pipeline: SuperPoint + LightGlue
   - Strategy: Matching Low-Res
   - Quality: Low (for quick test)
5. Click "Run Pipeline"
6. Monitor logs
7. Download results when complete

---

## Troubleshooting

### Backend Issues

#### "Module not found" errors
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

#### "Port 8000 already in use"
```bash
# Find and kill the process
# Linux/Mac:
lsof -ti:8000 | xargs kill -9

# Windows:
netstat -ano | findstr :8000
taskkill /PID [PID] /F
```

#### "Cannot connect to RunPod"
1. Verify SSH credentials in `.env`
2. Test SSH manually:
   ```bash
   ssh -i /path/to/key -p PORT root@ssh.runpod.io
   ```
3. Check RunPod pod is running
4. Verify firewall settings

### Frontend Issues

#### "npm install" fails
```bash
# Clear cache and retry
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

#### "Port 3000 already in use"
```bash
# Change port in package.json
"dev": "next dev -p 3001"
```

#### "Cannot connect to backend"
1. Verify backend is running on port 8000
2. Check `.env.local` has correct API URL
3. Check CORS settings in backend

### RunPod Issues

#### "SSH connection timeout"
- Check pod is running
- Verify SSH port is correct
- Check network connectivity

#### "Permission denied (publickey)"
- Verify SSH key path in `.env`
- Check key permissions: `chmod 600 ~/.ssh/runpod_key`
- Ensure public key is added to RunPod

#### "Deep Image Matching not found"
```bash
# SSH into pod and install
ssh -i ~/.ssh/runpod_key -p PORT root@ssh.runpod.io
pip install deep-image-matching
```

### Upload Issues

#### "File too large"
- Check `MAX_UPLOAD_SIZE` in `.env`
- Increase if needed (in bytes)

#### "Invalid ZIP file"
- Ensure file is a valid ZIP
- Check ZIP contains image files
- Try creating ZIP with different tool

### Pipeline Execution Issues

#### "Out of memory"
- Reduce quality setting
- Enable tiling for large images
- Use smaller images
- Upgrade GPU on RunPod

#### "Pipeline fails immediately"
- Check logs for error messages
- Verify images are in correct format
- Check RunPod disk space
- Verify DIM installation

---

## Next Steps

1. **Read Documentation**
   - [API Documentation](docs/API.md)
   - [Pipeline Configuration](docs/PIPELINES.md)
   - [Architecture](docs/ARCHITECTURE.md)

2. **Customize Configuration**
   - Adjust pipeline settings
   - Configure camera parameters
   - Set up presets

3. **Production Deployment**
   - See [Deployment Guide](docs/DEPLOYMENT.md)
   - Set up HTTPS/WSS
   - Configure authentication
   - Set up monitoring

4. **Optimize Performance**
   - Tune pipeline parameters
   - Monitor GPU usage
   - Implement caching
   - Set up cleanup jobs

---

## Getting Help

- **Documentation**: Check `/docs` directory
- **API Reference**: http://localhost:8000/docs
- **Logs**: Check terminal output for errors
- **RunPod Status**: Check pod dashboard
- **GitHub Issues**: Report bugs and request features

---

## Useful Commands

```bash
# Start everything with Make
make install    # Install dependencies
make dev        # Start dev servers
make test       # Run tests
make clean      # Clean build artifacts

# Docker deployment
docker-compose up -d      # Start services
docker-compose logs -f    # View logs
docker-compose down       # Stop services

# Backend commands
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
pytest

# Frontend commands
cd frontend
npm run dev
npm run build
npm start
```
