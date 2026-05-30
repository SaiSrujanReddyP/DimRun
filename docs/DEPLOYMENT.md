# Deployment Guide

## Prerequisites

### RunPod Setup
1. Create a RunPod account at https://runpod.io
2. Deploy a GPU pod with:
   - CUDA-enabled GPU (RTX 3090, 4090, A100, etc.)
   - Ubuntu 22.04 or later
   - At least 50GB storage
3. Install Deep Image Matching on the pod:
   ```bash
   pip install deep-image-matching
   ```
4. Set up SSH access:
   - Generate SSH key pair
   - Add public key to RunPod pod
   - Note the SSH connection details

### Local Setup
- Python 3.9+
- Node.js 18+
- npm or yarn

## Backend Deployment

### 1. Install Dependencies
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
```

Edit `.env` with your RunPod credentials:
```env
RUNPOD_API_KEY=your_api_key
RUNPOD_POD_ID=your_pod_id
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22222
RUNPOD_SSH_USER=root
RUNPOD_SSH_KEY_PATH=/path/to/your/ssh/key
```

### 3. Run Backend
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

For production:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Frontend Deployment

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Configure Environment
```bash
cp .env.local.example .env.local
```

Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://your-backend-url:8000
NEXT_PUBLIC_WS_URL=ws://your-backend-url:8000
```

### 3. Build and Run
Development:
```bash
npm run dev
```

Production:
```bash
npm run build
npm start
```

## Docker Deployment

### Backend Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile
```dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

CMD ["npm", "start"]
```

### Docker Compose
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    env_file:
      - ./backend/.env
    volumes:
      - ./backend/uploads:/app/uploads
      - ./backend/results:/app/results

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
      - NEXT_PUBLIC_WS_URL=ws://localhost:8000
    depends_on:
      - backend
```

Run with:
```bash
docker-compose up -d
```

## Production Considerations

### Security
- Use HTTPS/WSS in production
- Implement authentication and authorization
- Validate file uploads (size, type, content)
- Rate limit API endpoints
- Secure SSH keys (use secrets management)

### Performance
- Use a reverse proxy (nginx, Caddy)
- Enable gzip compression
- Implement caching for static assets
- Use a CDN for frontend
- Monitor GPU usage on RunPod

### Monitoring
- Set up logging (ELK stack, CloudWatch)
- Monitor API performance
- Track RunPod costs
- Alert on failures

### Scaling
- Use a job queue (Celery, RQ) for pipeline execution
- Implement multiple RunPod pods for parallel processing
- Use load balancing for backend
- Consider serverless for frontend (Vercel, Netlify)
