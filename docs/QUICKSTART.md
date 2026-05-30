# Quick Start Guide

Get your Deep Image Matching Pipeline Runner up and running in 5 minutes!

## Step 1: Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd dim-pipeline-runner

# Create necessary directories
mkdir -p backend/uploads backend/results
```

## Step 2: Configure RunPod

1. **Get RunPod SSH credentials:**
   - Go to https://runpod.io
   - Deploy a GPU pod
   - Note your SSH connection details

2. **Configure backend:**
   ```bash
   cd backend
   cp .env.example .env
   ```

3. **Edit `.env` with your RunPod details:**
   ```env
   RUNPOD_SSH_HOST=ssh.runpod.io
   RUNPOD_SSH_PORT=22222
   RUNPOD_SSH_USER=root
   RUNPOD_SSH_KEY_PATH=/path/to/your/ssh/key
   ```

## Step 3: Start Backend

```bash
# Install Python dependencies
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start the server
uvicorn app.main:app --reload
```

Backend will be available at: http://localhost:8000

## Step 4: Start Frontend

```bash
# In a new terminal
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.local.example .env.local

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## Step 5: Test the Application

1. Open http://localhost:3000 in your browser
2. Drag and drop a ZIP file containing images
3. Configure pipeline settings:
   - Pipeline: SuperPoint + LightGlue
   - Strategy: Matching Low-Res
   - Quality: Medium
4. Click "Run Pipeline"
5. Watch logs in real-time
6. Download results when complete

## Using Docker (Alternative)

```bash
# Start everything with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Troubleshooting

### Backend won't start
- Check Python version (3.9+)
- Verify `.env` file exists and is configured correctly
- Check `.env` file format (use JSON arrays for lists)
- Ensure ports 8000 is available
- Run configuration validation: `curl http://localhost:8000/api/config/validate`

### Configuration errors
```bash
# Check configuration format
cat backend/.env

# Validate configuration
curl http://localhost:8000/api/config/validate

# Create .env from example
curl -X POST http://localhost:8000/api/config/create-env
```

### List variable format errors
```bash
# Wrong format:
ALLOWED_EXTENSIONS=jpg,png

# Correct formats:
ALLOWED_EXTENSIONS=[".jpg",".png"]  # JSON array (recommended)
ALLOWED_EXTENSIONS=.jpg,.png        # Comma-separated (also works)
ALLOWED_EXTENSIONS=.zip             # Single value (also works)
```

### Frontend won't start
- Check Node.js version (18+)
- Run `npm install` again
- Verify `.env.local` file exists

### Can't connect to RunPod
- Verify SSH credentials in `.env`
- Test SSH connection manually:
  ```bash
  ssh -i /path/to/key -p PORT USER@HOST
  ```
- Check RunPod pod is running

### Upload fails
- Check file is a valid ZIP
- Verify file size < 5GB
- Check `backend/uploads` directory exists and is writable

## Next Steps

- Read [Environment Setup Guide](docs/SETUP_ENVIRONMENT.md) for detailed setup information
- Read [API Documentation](docs/API.md)
- Learn about [Pipeline Configuration](docs/PIPELINES.md)
- See [Deployment Guide](docs/DEPLOYMENT.md) for production setup

## Support

For issues and questions:
- Check the documentation in `/docs`
- Review error logs in the terminal
- Verify RunPod pod status and GPU availability
