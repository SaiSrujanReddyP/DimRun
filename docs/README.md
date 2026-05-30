# Deep Image Matching Pipeline Runner

A full-stack web application for running Deep Image Matching (DIM) pipelines on remote RunPod GPU instances with authentication and cloud-ready architecture.

## 🌟 Features

- 🔐 **User Authentication** - Secure sign-in/sign-up with Clerk
- 🎨 **Modern Landing Page** - Professional homepage with features showcase
- 🚀 **Web-based UI** - Modern React interface for pipeline configuration
- 🔧 **Environment Setup** - One-click RunPod environment preparation
- 📦 **Drag-and-drop Upload** - Easy ZIP file upload with validation
- ⚙️ **Flexible Configuration** - Multiple pipelines, strategies, and quality settings
- 📊 **Real-time Logs** - Live log streaming via WebSocket
- 💾 **Result Management** - Automatic compression and download
- 🔄 **Multiple Datasets** - Support for various image collections
- 📝 **Run History** - Track all pipeline executions
- 🎯 **GPU Monitoring** - Real-time GPU status on RunPod
- 🔒 **JWT Verification** - Secure backend API with token validation
- ☁️ **Cloud-Ready** - Prepared for AWS S3 and ECS deployment

## 🏗️ Architecture

### Frontend (Next.js + React + TypeScript + Clerk)
- Modern, responsive UI with Tailwind CSS
- Clerk authentication with OAuth support
- Protected routes with middleware
- Landing page with features showcase
- Real-time log viewer with color-coded output
- File upload with drag-and-drop support
- Dynamic configuration panel
- WebSocket integration for live updates

### Backend (FastAPI + Python + JWT)
- RESTful API with automatic documentation
- JWT token verification with Clerk
- WebSocket server for log streaming
- SSH-based RunPod integration (AsyncSSH)
- Async file handling and streaming
- Pipeline command generation
- Result compression and cleanup
- Optional S3 integration ready

### RunPod Integration
- SSH connection management
- File upload/download via SFTP
- Remote command execution
- GPU monitoring
- Workspace management

## 📁 Project Structure

```
dim-pipeline-runner/
├── frontend/                 # Next.js frontend application
│   ├── src/
│   │   ├── app/             # Next.js app directory
│   │   │   ├── page.tsx     # Landing page (public)
│   │   │   ├── layout.tsx   # Root layout with ClerkProvider
│   │   │   ├── dashboard/   # Protected dashboard
│   │   │   ├── sign-in/     # Sign in page
│   │   │   ├── sign-up/     # Sign up page
│   │   │   └── globals.css  # Global styles
│   │   ├── components/      # React components
│   │   │   ├── FileUpload.tsx
│   │   │   ├── ConfigPanel.tsx
│   │   │   ├── LogViewer.tsx
│   │   │   └── SetupPanel.tsx
│   │   ├── middleware.ts    # Route protection
│   │   └── types/           # TypeScript definitions
│   ├── package.json
│   ├── tsconfig.json
│   ├── .env.local.example   # Includes Clerk keys
│   └── Dockerfile
│
├── backend/                  # FastAPI backend application
│   ├── app/
│   │   ├── main.py          # FastAPI application
│   │   ├── routes.py        # API endpoints
│   │   ├── models.py        # Pydantic models
│   │   ├── config.py        # Configuration (with Clerk/AWS)
│   │   ├── auth/            # Authentication module
│   │   │   ├── __init__.py
│   │   │   └── clerk.py     # JWT verification
│   │   ├── runpod_client.py # RunPod SSH client (AsyncSSH)
│   │   ├── pipeline.py      # Pipeline execution
│   │   ├── setup.py         # Environment setup
│   │   └── utils.py         # Utility functions
│   ├── tests/               # Test suite
│   ├── requirements.txt     # Includes JWT dependencies
│   ├── .env.example         # Includes Clerk/AWS config
│   └── Dockerfile
│
├── docs/                     # Documentation
│   ├── API.md               # API reference
│   ├── PIPELINES.md         # Pipeline guide
│   ├── CONFIGURATION.md     # Configuration guide
│   └── DEPLOYMENT.md        # Deployment instructions
│
├── AUTH_SETUP_GUIDE.md      # Authentication setup (15 min)
├── AUTHENTICATION_IMPLEMENTATION_SUMMARY.md
├── docker-compose.yml        # Docker Compose configuration
├── Makefile                  # Build automation
├── QUICKSTART.md            # Quick start guide
└── README.md                # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- RunPod account with GPU pod
- SSH access to RunPod pod
- Clerk account (free tier available) - for authentication

### 1. Clone Repository
```bash
git clone <your-repo-url>
cd dim-pipeline-runner
```

### 2. Setup Authentication (15 minutes)

**Get Clerk API Keys:**
1. Sign up at [https://clerk.com](https://clerk.com)
2. Create a new application
3. Copy your API keys

**Configure Frontend:**
```bash
cd frontend
cp .env.local.example .env.local
# Edit .env.local and add your Clerk keys:
# NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
# CLERK_SECRET_KEY=sk_test_...
```

**Configure Backend:**
```bash
cd backend
cp .env.example .env
# Edit .env with RunPod SSH credentials AND Clerk keys
```

See **[AUTH_SETUP_GUIDE.md](AUTH_SETUP_GUIDE.md)** for detailed authentication setup.

### 3. Start Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend available at: **http://localhost:8000**

### 4. Start Frontend
```bash
cd frontend
npm install
npm run dev
```

Frontend available at: **http://localhost:3000**

### 5. Using Docker (Alternative)
```bash
docker-compose up -d
```

See [QUICKSTART.md](QUICKSTART.md) for detailed instructions.

## 🎮 Usage

1. **Visit Landing Page**: Go to http://localhost:3000
2. **Sign Up**: Click "Get Started" and create an account
3. **Access Dashboard**: You'll be redirected to the protected dashboard
4. **Setup Environment**: Click "Setup Environment" to prepare RunPod (first time only)
5. **Upload Dataset**: Drag and drop a ZIP file containing images
6. **Configure Pipeline**: Select pipeline, strategy, quality, and options
7. **Run Pipeline**: Click "Run Pipeline" to start execution
8. **Monitor Progress**: Watch real-time logs in the log viewer
9. **Download Results**: Download compressed results when complete
10. **Sign Out**: Click your profile picture to sign out

## 🔧 Configuration

### Available Pipelines
- **SuperPoint + LightGlue** - General-purpose matching
- **KeyNetAffNet + HardNet** - High-accuracy matching
- **RoMa** - Dense matching for challenging scenarios
- **LoFTR** - Low-texture scenes
- **DISK + LightGlue** - Fast processing

### Matching Strategies
- **Matching Low-Res** - Fast, uses downsampled images
- **Brute Force** - Matches all pairs (thorough but slow)
- **Sequential** - Ordered datasets with overlap
- **Retrieval** - Large, unordered datasets

### Quality Settings
- **Low** - Fast preview
- **Medium** - Balanced (recommended)
- **High** - Better accuracy
- **Highest** - Maximum quality

See [PIPELINES.md](docs/PIPELINES.md) for detailed configuration guide.

## 📚 Documentation

- **[Authentication Setup](AUTH_SETUP_GUIDE.md)** - Setup Clerk authentication (15 min)
- **[Quick Start Guide](QUICKSTART.md)** - Get started in 5 minutes
- **[API Documentation](docs/API.md)** - Complete API reference
- **[Pipeline Configuration](docs/PIPELINES.md)** - Pipeline options and examples
- **[Configuration Guide](docs/CONFIGURATION.md)** - Environment variables and settings
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Production deployment
- **[Implementation Summary](AUTHENTICATION_IMPLEMENTATION_SUMMARY.md)** - Auth architecture

## 🧪 Testing

```bash
cd backend
pytest
```

## 🛠️ Development

### Using Makefile
```bash
make install      # Install dependencies
make dev          # Start development servers
make test         # Run tests
make build        # Build for production
make docker-up    # Start with Docker
```

### API Documentation
Visit http://localhost:8000/docs for interactive API documentation (Swagger UI).

## 🐳 Docker Deployment

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🔐 Security Notes

- ✅ **Authentication**: Clerk-powered user authentication with JWT
- ✅ **Route Protection**: Middleware-based route protection
- ✅ **Token Verification**: Backend JWT validation
- ⚠️ Store SSH keys securely (use environment variables or secrets management)
- ⚠️ Validate all file uploads
- ⚠️ Use HTTPS/WSS in production
- ⚠️ Rate limit API endpoints
- ⚠️ Enable CORS only for trusted domains

### Optional: Protect Backend Routes

To require authentication for backend endpoints:

```python
from fastapi import Depends
from app.auth.clerk import require_auth

@router.post("/upload")
async def upload_file(
    file: UploadFile,
    user = Depends(require_auth)  # Requires authentication
):
    user_id = user["sub"]  # Get authenticated user ID
    # ... your code
```

See [AUTH_SETUP_GUIDE.md](AUTH_SETUP_GUIDE.md) for details.

## 📊 Performance Tips

1. Start with **low quality** for testing
2. Use **sequential strategy** for ordered datasets
3. Enable **tiling** only for large images (>4K)
4. Monitor GPU memory usage
5. Clean up old results regularly

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

[Your License Here]

## 🙏 Acknowledgments

- [Deep Image Matching](https://github.com/3DOM-FBK/deep-image-matching) - Core matching library
- [RunPod](https://runpod.io) - GPU infrastructure
- [FastAPI](https://fastapi.tiangolo.com/) - Backend framework
- [Next.js](https://nextjs.org/) - Frontend framework

## 📧 Support

For issues and questions:
- Check the [documentation](docs/)
- Review [API reference](docs/API.md)
- Open an issue on GitHub


## Configuration

The application uses environment variables for configuration. See [Configuration Guide](docs/CONFIGURATION.md) for details.

### Quick Configuration

**Backend** (`backend/.env`):
```bash
# Required - RunPod
RUNPOD_SSH_HOST=ssh.runpod.io
RUNPOD_SSH_PORT=22
RUNPOD_SSH_USER=root

# Required - Clerk Authentication
CLERK_SECRET_KEY=sk_test_your_key_here
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_your_key_here

# Optional (with safe defaults)
ALLOWED_EXTENSIONS=[".zip"]
CORS_ORIGINS=["http://localhost:3000"]
```

**Frontend** (`frontend/.env.local`):
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Clerk Authentication
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_your_key_here
CLERK_SECRET_KEY=sk_test_your_key_here
```

### Configuration Formats

List variables support multiple formats:
- **JSON Array**: `ALLOWED_EXTENSIONS=[".zip",".tar.gz"]` (recommended)
- **Comma-separated**: `ALLOWED_EXTENSIONS=.zip,.tar.gz`
- **Single value**: `ALLOWED_EXTENSIONS=.zip`

See [Configuration Guide](docs/CONFIGURATION.md) for complete details.


## Recent Updates

### v2.0.0 - Authentication & Cloud-Ready Architecture
- ✅ **Clerk Authentication** - Secure sign-in/sign-up with OAuth
- ✅ **Landing Page** - Modern homepage with features showcase
- ✅ **Protected Routes** - Middleware-based route protection
- ✅ **JWT Verification** - Backend token validation
- ✅ **User Management** - Profile button and sign out
- ✅ **AWS Ready** - Prepared for S3 and ECS deployment

See [AUTHENTICATION_IMPLEMENTATION_SUMMARY.md](AUTHENTICATION_IMPLEMENTATION_SUMMARY.md) for details.

### v1.2.0 - AsyncSSH Migration
- ✅ **No more deprecation warnings!**
- ✅ Replaced Paramiko with AsyncSSH
- ✅ ~60% faster SSH connections
- ✅ True async I/O performance
- ✅ 100% backward compatible

See [MIGRATION_TO_ASYNCSSH.md](MIGRATION_TO_ASYNCSSH.md) for details.

### v1.1.0 - Environment Setup & Configuration
- ✅ One-click RunPod environment setup
- ✅ Robust configuration parsing
- ✅ Multiple format support for list variables
- ✅ No crashes from invalid config

See [CHANGELOG.md](CHANGELOG.md) for complete history.
