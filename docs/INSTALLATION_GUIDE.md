# Installation Guide

## Quick Installation

### 1. Install Backend Dependencies

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Dependencies Installed**:
- FastAPI 0.109.0
- Uvicorn 0.27.0
- AsyncSSH 2.14.2 (modern SSH library)
- Pydantic 2.5.3
- And more...

### 2. Configure Backend

```bash
# Copy example configuration
cp .env.example .env

# Edit with your settings
nano .env
```

**Minimum Required**:
```bash
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22
RUNPOD_SSH_USER=root
```

### 3. Start Backend

```bash
uvicorn app.main:app --reload
```

**Expected Output**:
```
INFO: Started server process [12345]
INFO: Configuration is valid
INFO: Allowed extensions: ['.zip']
INFO: Application startup complete.
```

✅ **No deprecation warnings!**

### 4. Install Frontend Dependencies

```bash
cd ../frontend

# Install dependencies
npm install
```

### 5. Configure Frontend

```bash
# Copy example configuration
cp .env.local.example .env.local

# Edit if needed (defaults work for local development)
```

### 6. Start Frontend

```bash
npm run dev
```

**Access**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Detailed Installation

### System Requirements

**Backend**:
- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment support

**Frontend**:
- Node.js 18 or higher
- npm (comes with Node.js)

**RunPod**:
- Active RunPod account
- GPU pod deployed
- SSH access configured

### Backend Installation Steps

#### 1. Clone Repository
```bash
git clone <your-repo-url>
cd dim-pipeline-runner
```

#### 2. Set Up Python Environment
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Verify activation
which python  # Should show venv path
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

**What Gets Installed**:
- **FastAPI**: Web framework
- **Uvicorn**: ASGI server
- **AsyncSSH**: Modern SSH library (no deprecation warnings!)
- **Pydantic**: Data validation
- **aiofiles**: Async file operations
- **websockets**: Real-time communication

#### 4. Configure Environment
```bash
cp .env.example .env
```

**Edit `.env`**:
```bash
# Required
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22222  # Your pod's SSH port
RUNPOD_SSH_USER=root
RUNPOD_SSH_KEY_PATH=/path/to/your/ssh/key

# Optional (has defaults)
ALLOWED_EXTENSIONS=.zip
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

#### 5. Create Required Directories
```bash
mkdir -p uploads results
```

#### 6. Test Backend
```bash
uvicorn app.main:app --reload
```

**Verify**:
```bash
# Test root endpoint
curl http://localhost:8000/

# Test health check
curl http://localhost:8000/api/health

# View API docs
open http://localhost:8000/docs
```

### Frontend Installation Steps

#### 1. Navigate to Frontend
```bash
cd ../frontend
```

#### 2. Install Dependencies
```bash
npm install
```

**What Gets Installed**:
- **Next.js 14**: React framework
- **React 18**: UI library
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling
- **Axios**: HTTP client
- **react-dropzone**: File upload

#### 3. Configure Environment
```bash
cp .env.local.example .env.local
```

**Edit `.env.local`** (optional):
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

#### 4. Test Frontend
```bash
npm run dev
```

**Access**: http://localhost:3000

### Docker Installation (Alternative)

#### Using Docker Compose
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

**Services**:
- Backend: http://localhost:8000
- Frontend: http://localhost:3000

## Verification

### Backend Verification

1. **Server Running**:
   ```bash
   curl http://localhost:8000/
   ```
   Expected: `{"name": "Deep Image Matching Pipeline Runner", ...}`

2. **Configuration Valid**:
   ```bash
   curl http://localhost:8000/api/config/validate
   ```
   Expected: `{"valid": true, ...}`

3. **No Deprecation Warnings**:
   Check terminal output - should be clean!

### Frontend Verification

1. **Page Loads**: Visit http://localhost:3000
2. **Setup Panel Visible**: See "RunPod Environment" section
3. **No Console Errors**: Check browser console (F12)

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
# Find and kill process (Linux/Mac)
lsof -ti:8000 | xargs kill -9

# Find and kill process (Windows)
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

#### Configuration errors
```bash
# Validate configuration
curl http://localhost:8000/api/config/validate

# Check .env file format
cat backend/.env
```

### Frontend Issues

#### "npm install" fails
```bash
# Clear cache
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

#### "Port 3000 already in use"
```bash
# Change port in package.json
"dev": "next dev -p 3001"
```

#### Cannot connect to backend
```bash
# Verify backend is running
curl http://localhost:8000/

# Check .env.local
cat frontend/.env.local
```

### SSH Connection Issues

#### Cannot connect to RunPod
```bash
# Test SSH manually
ssh -i /path/to/key -p PORT root@ssh.runpod.io

# Check SSH key permissions
chmod 600 /path/to/ssh/key

# Verify pod is running in RunPod dashboard
```

## Upgrade from Previous Version

### From v1.0.0 or v1.1.0

#### 1. Update Dependencies
```bash
cd backend
pip install -r requirements.txt
```

This will:
- ✅ Uninstall Paramiko
- ✅ Install AsyncSSH
- ✅ Update other dependencies

#### 2. Restart Backend
```bash
uvicorn app.main:app --reload
```

#### 3. Verify No Warnings
Check terminal - should see:
```
INFO: Started server process [12345]
INFO: Configuration is valid
INFO: Application startup complete.
```

✅ **No TripleDES warnings!**

### No Code Changes Required

The migration is **100% backward compatible**. All existing code works without modification.

## Production Installation

### Backend (Production)

```bash
# Install dependencies
pip install -r requirements.txt

# Run with production settings
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend (Production)

```bash
# Build for production
npm run build

# Start production server
npm start
```

### Using Docker

```bash
# Build and start
docker-compose up -d

# Scale services
docker-compose up -d --scale backend=3
```

## Next Steps

1. **Configure RunPod**: Set up SSH credentials in `.env`
2. **Test Connection**: Use "Check Status" in UI
3. **Setup Environment**: Click "Setup Environment" button
4. **Upload Dataset**: Try uploading a test ZIP file
5. **Run Pipeline**: Execute your first pipeline

## Support

- **Documentation**: See `/docs` directory
- **API Reference**: http://localhost:8000/docs
- **Configuration Guide**: [CONFIGURATION.md](docs/CONFIGURATION.md)
- **Migration Guide**: [MIGRATION_TO_ASYNCSSH.md](MIGRATION_TO_ASYNCSSH.md)

---

**Installation Complete!** 🎉

Your Deep Image Matching Pipeline Runner is ready to use with the modern AsyncSSH library - no deprecation warnings!
