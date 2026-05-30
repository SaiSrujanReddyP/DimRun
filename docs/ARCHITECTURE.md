# System Architecture

## Overview

The Deep Image Matching Pipeline Runner is a distributed system that coordinates between a web frontend, a Python backend, and remote GPU instances on RunPod.

## Component Diagram

```
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│                 │         │                 │         │                 │
│  Web Browser    │◄───────►│  FastAPI        │◄───────►│  RunPod GPU     │
│  (Next.js)      │  HTTP   │  Backend        │   SSH   │  Instance       │
│                 │  WS     │                 │  SFTP   │                 │
└─────────────────┘         └─────────────────┘         └─────────────────┘
       │                            │                            │
       │                            │                            │
       ▼                            ▼                            ▼
  User Actions              File Management              DIM Pipeline
  Configuration             API Endpoints                GPU Processing
  Log Viewing               WebSocket Server             Result Generation
```

## Data Flow

### 1. Upload Phase
```
User → Frontend → Backend → Local Storage
                           ↓
                    Validation & Hashing
```

### 2. Execution Phase
```
Frontend → Backend → RunPod (SSH)
   ↓         ↓           ↓
Request   Connect    Prepare Workspace
   ↓         ↓           ↓
Config    Upload     Extract Images
   ↓         ↓           ↓
Start     Execute    Run DIM Pipeline
   ↓         ↓           ↓
Monitor   Stream     Generate Logs
   ↓         ↓           ↓
Display   Forward    Complete
```

### 3. Download Phase
```
RunPod → Compress Results → Backend Cache → Frontend → User
         (tar.gz)            (Local Storage)   (Download)
```

## Frontend Architecture

### Technology Stack
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: React Hooks
- **HTTP Client**: Axios
- **WebSocket**: Native WebSocket API

### Component Hierarchy
```
App (page.tsx)
├── FileUpload
│   └── Dropzone
├── ConfigPanel
│   ├── Pipeline Selector
│   ├── Strategy Selector
│   ├── Quality Selector
│   └── Options (Overlap, Tiling)
└── LogViewer
    └── Log Lines (color-coded)
```

### State Management
- **Local State**: React useState for UI state
- **File State**: Selected file, upload progress
- **Config State**: Pipeline configuration
- **Run State**: Run ID, status, logs
- **WebSocket**: Real-time log streaming

## Backend Architecture

### Technology Stack
- **Framework**: FastAPI
- **Language**: Python 3.11
- **Async**: asyncio, aiofiles
- **SSH Client**: Paramiko
- **Validation**: Pydantic
- **WebSocket**: FastAPI WebSocket

### Module Structure

#### `main.py`
- FastAPI application initialization
- CORS middleware
- Route registration
- Startup/shutdown events

#### `routes.py`
- API endpoint handlers
- Request validation
- Response formatting
- WebSocket endpoint

#### `models.py`
- Pydantic models for validation
- Enums for configuration options
- Request/response schemas

#### `config.py`
- Environment variable loading
- Application settings
- RunPod configuration

#### `runpod_client.py`
- SSH connection management
- SFTP file operations
- Remote command execution
- GPU monitoring

#### `pipeline.py`
- Command generation
- Pipeline execution
- Log streaming
- Result handling

#### `utils.py`
- File validation
- Hash calculation
- Disk usage monitoring
- Cleanup utilities

### API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Health check |
| POST | `/upload` | Upload dataset |
| POST | `/run/{run_id}` | Start pipeline |
| GET | `/runs` | List all runs |
| GET | `/runs/{run_id}` | Get run details |
| GET | `/download/{run_id}` | Download results |
| WS | `/ws/logs/{run_id}` | Stream logs |

## RunPod Integration

### Connection Management
- **Protocol**: SSH (port 22 or custom)
- **Authentication**: SSH key-based
- **Client**: Paramiko (Python SSH library)
- **Connection Pooling**: Single persistent connection

### File Operations
- **Upload**: SFTP put (streaming)
- **Download**: SFTP get (streaming)
- **Extraction**: Remote unzip command
- **Compression**: Remote tar command

### Command Execution
- **Method**: SSH exec_command
- **Streaming**: Line-by-line output
- **Error Handling**: stderr capture
- **Exit Codes**: Status monitoring

### Workspace Structure on RunPod
```
/workspace/
├── images/              # Extracted images
├── yaml/                # Configuration files
│   ├── cameras.yaml
│   └── *.yaml          # Pipeline configs
├── runs/                # Pipeline outputs
│   └── {run_id}/
│       ├── matches/
│       ├── features/
│       └── results/
└── results_{run_id}.tar.gz  # Compressed results
```

## Security Considerations

### Authentication
- SSH key-based authentication (no passwords)
- Environment variable storage for credentials
- No hardcoded secrets

### File Validation
- ZIP file integrity checks
- File size limits (5GB default)
- Extension validation
- Content validation (image files)

### Network Security
- CORS configuration
- WebSocket origin validation
- Rate limiting (recommended)
- HTTPS/WSS in production

### Data Privacy
- Temporary file cleanup
- Automatic old file deletion
- No persistent user data
- Secure SSH key storage

## Scalability Considerations

### Current Limitations
- Single RunPod instance
- In-memory run tracking
- Sequential pipeline execution
- Local file storage

### Scaling Strategies

#### Horizontal Scaling
- Multiple RunPod pods
- Load balancing
- Distributed file storage (S3, MinIO)
- Message queue (Celery, RQ)

#### Vertical Scaling
- Larger GPU instances
- More storage
- Faster network

#### Database Integration
- PostgreSQL for run tracking
- Redis for caching
- MongoDB for logs

#### Queue System
```
Frontend → Backend → Queue → Workers → RunPod Instances
                      ↓
                   Database
```

## Monitoring and Logging

### Application Logs
- Python logging module
- Log levels: DEBUG, INFO, WARNING, ERROR
- Structured logging (JSON)

### Metrics to Monitor
- API response times
- Upload/download speeds
- Pipeline execution times
- GPU utilization
- Disk usage
- Error rates

### Recommended Tools
- **Logging**: ELK Stack, CloudWatch
- **Metrics**: Prometheus, Grafana
- **Tracing**: Jaeger, OpenTelemetry
- **Alerts**: PagerDuty, Slack

## Error Handling

### Frontend
- Try-catch blocks for async operations
- User-friendly error messages
- Retry logic for network failures
- WebSocket reconnection

### Backend
- Exception handlers
- HTTP status codes
- Detailed error responses
- Graceful degradation

### RunPod
- Connection retry logic
- Command timeout handling
- SSH reconnection
- Partial result recovery

## Performance Optimization

### Frontend
- Code splitting
- Lazy loading
- Image optimization
- Caching strategies

### Backend
- Async I/O operations
- Streaming file uploads
- Connection pooling
- Response compression

### RunPod
- Parallel file operations
- Efficient compression
- Incremental uploads
- Result caching

## Future Enhancements

1. **Multi-user Support**
   - User authentication
   - Per-user quotas
   - Shared datasets

2. **Advanced Features**
   - Pipeline presets
   - Batch processing
   - Result comparison
   - Visualization tools

3. **Infrastructure**
   - Kubernetes deployment
   - Auto-scaling
   - Multi-region support
   - CDN integration

4. **Monitoring**
   - Real-time dashboards
   - Cost tracking
   - Performance analytics
   - Usage reports
