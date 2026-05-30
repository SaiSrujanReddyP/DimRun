# Environment Setup Feature

## Overview

The "Setup Environment" feature automates the preparation of a fresh RunPod container for Deep Image Matching (DIM) execution. This eliminates the need for manual terminal setup.

## Features

### 1. Automatic Environment Setup
- **One-Click Setup**: Click "Setup Environment" to automatically install and configure DIM
- **Real-Time Logs**: Watch the setup progress with live log streaming
- **Status Indicators**: Visual feedback showing installation status
- **GPU Verification**: Automatic GPU detection and verification

### 2. Environment Status Checking
- **Check Status**: Verify current environment state
- **Status Badges**: Visual indicators for DIM, Workspace, and GPU status
- **Quick Verification**: Fast check without full setup

### 3. Reinstall Option
- **Reinstall Environment**: Clean reinstall of DIM if needed
- **Force Update**: Update to latest version
- **Troubleshooting**: Fix broken installations

## User Interface

### Setup Panel Location
The Setup Panel is located at the top of the main dashboard, above the file upload section.

### Components

#### Status Badges
- **DIM**: ✅ (installed) or ❌ (not installed)
- **Workspace**: ✅ (ready) or ❌ (not ready)
- **GPU**: ✅ (available) or ⚠️ (not detected)

#### Action Buttons
1. **Setup Environment** - Initial setup (blue button)
2. **Reinstall Environment** - Clean reinstall (orange button)
3. **Check Status** - Verify current state (gray button)
4. **Show/Hide Logs** - Toggle log visibility (gray button)

#### Log Viewer
- Real-time log streaming
- Color-coded messages:
  - 🟢 Green: Success messages
  - 🔴 Red: Errors
  - 🟡 Yellow: Warnings
  - 🔵 Blue: Section headers
  - ⚪ White: General logs

## Setup Process

### What Gets Installed

1. **System Packages**
   - git
   - unzip
   - screen
   - python3-pip

2. **Deep Image Matching**
   - Cloned from official repository
   - Installed with pip (editable mode)
   - pycolmap dependency

3. **Workspace Structure**
   ```
   /workspace/
   ├── deep-image-matching/  # DIM installation
   ├── images/               # Image storage
   ├── yaml/                 # Configuration files
   └── runs/                 # Pipeline outputs
   ```

4. **GPU Verification**
   - Runs nvidia-smi
   - Verifies CUDA availability
   - Reports GPU model and memory

### Setup Script

The backend executes the following bash script:

```bash
#!/bin/bash
set -e

echo "===== STARTING SETUP ====="

# Update system
apt update && apt install -y git unzip screen python3-pip

# Move to workspace
cd /workspace

# Clone repository if not exists
if [ ! -d "deep-image-matching" ]; then
    git clone https://github.com/3DOM-FBK/deep-image-matching.git
fi

# Install Python dependencies
cd deep-image-matching
pip install -e .
pip install pycolmap

# Create standard folders
mkdir -p /workspace/images
mkdir -p /workspace/yaml
mkdir -p /workspace/runs

# GPU check
nvidia-smi

echo "===== SETUP COMPLETE ====="
```

## API Endpoints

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

### Start Setup
```http
POST /api/setup/install?reinstall=false
```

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

**Messages:**
```json
{
  "type": "log",
  "message": "Installing Deep Image Matching..."
}
```

```json
{
  "status": "completed",
  "message": "Environment setup completed successfully!",
  "dim_installed": true,
  "workspace_ready": true,
  "gpu_available": true
}
```

## Usage Flow

### First-Time Setup

1. **Open Application**
   - Navigate to http://localhost:3000
   - Setup panel appears at top

2. **Check Status** (Optional)
   - Click "Check Status" to verify current state
   - View status badges

3. **Start Setup**
   - Click "Setup Environment"
   - Button becomes disabled
   - Logs panel appears automatically

4. **Monitor Progress**
   - Watch real-time logs
   - See each step execute
   - Wait for completion message

5. **Verify Success**
   - Status badges turn green (✅)
   - "Environment Ready" message appears
   - Ready to upload and run pipelines

### Reinstall

1. **Click "Reinstall Environment"**
   - Available after initial setup
   - Orange button

2. **Confirm Action**
   - Removes existing installation
   - Clones fresh copy
   - Reinstalls dependencies

3. **Monitor Progress**
   - Same as initial setup
   - Watch logs for completion

## Safety Features

### Smart Detection
- **Skip if Already Installed**: Checks before installing
- **Preserve Existing**: Won't overwrite unless reinstalling
- **Verify Before Proceed**: Confirms environment state

### Error Handling
- **Connection Errors**: Clear error messages
- **Installation Failures**: Detailed error logs
- **Partial Installs**: Status shows what's missing

### User Feedback
- **Real-Time Updates**: Live log streaming
- **Status Indicators**: Visual feedback
- **Error Messages**: Clear, actionable errors
- **Success Confirmation**: Explicit completion message

## Troubleshooting

### Setup Fails

**Problem**: Setup button clicked but fails immediately

**Solutions**:
1. Check RunPod connection (Health Check)
2. Verify SSH credentials in backend `.env`
3. Ensure RunPod pod is running
4. Check logs for specific error

### DIM Not Detected After Setup

**Problem**: Setup completes but DIM shows as not installed

**Solutions**:
1. Click "Check Status" to refresh
2. Try "Reinstall Environment"
3. Check logs for installation errors
4. Verify internet connection on RunPod

### GPU Not Available

**Problem**: GPU shows ⚠️ after setup

**Solutions**:
1. Verify RunPod pod has GPU
2. Check CUDA drivers installed
3. Run `nvidia-smi` manually via SSH
4. Contact RunPod support

### Logs Not Appearing

**Problem**: Setup starts but no logs show

**Solutions**:
1. Click "Show Logs" button
2. Check browser console for errors
3. Verify WebSocket connection
4. Refresh page and try again

## Best Practices

### When to Use Setup

✅ **Use Setup When**:
- First time using the application
- After creating new RunPod pod
- After RunPod pod restart
- DIM installation is broken
- Want to update to latest DIM version

❌ **Don't Use Setup When**:
- Environment already working
- In middle of pipeline execution
- Just checking status

### Performance Tips

1. **Run Once**: Setup only needed once per pod
2. **Check First**: Use "Check Status" before setup
3. **Monitor Logs**: Watch for errors during setup
4. **Verify GPU**: Ensure GPU detected before running pipelines

### Maintenance

- **Regular Checks**: Periodically verify environment status
- **Update When Needed**: Reinstall for DIM updates
- **Clean Workspace**: Remove old runs to save space
- **Monitor Disk**: Check available storage

## Integration with Pipeline Execution

### Workflow

1. **Setup Environment** ✅
2. **Upload Images** 📦
3. **Configure Pipeline** ⚙️
4. **Run Pipeline** 🚀
5. **Download Results** 💾

### Dependencies

- Pipeline execution **requires** completed setup
- Upload works independently
- Configuration works independently
- Download requires completed pipeline

### Status Persistence

- Setup status cached in backend
- Survives page refresh
- Cleared on backend restart
- Re-check on reconnection

## Advanced Features

### Automatic Verification

After setup completes, the system automatically:
- ✅ Verifies DIM installation
- ✅ Checks workspace directories
- ✅ Tests GPU availability
- ✅ Updates status badges

### Idempotent Setup

- Safe to run multiple times
- Skips existing installations
- Only installs what's missing
- Preserves user data

### Concurrent Safety

- Only one setup at a time
- Button disabled during setup
- WebSocket handles disconnection
- Graceful error recovery

## Code Examples

### Frontend - Check Status

```typescript
const checkEnvironment = async () => {
  const response = await axios.get(`${API_URL}/api/setup/check`)
  console.log(response.data)
  // { dim_installed: true, workspace_ready: true, gpu_available: true }
}
```

### Frontend - Start Setup

```typescript
const startSetup = () => {
  const ws = new WebSocket(`${WS_URL}/api/ws/setup?reinstall=false`)
  
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data)
    if (data.type === 'log') {
      console.log(data.message)
    }
  }
}
```

### Backend - Check Environment

```python
from app.setup import EnvironmentSetup

env_status = await EnvironmentSetup.check_environment()
print(env_status)
# {'dim_installed': True, 'workspace_ready': True, 'gpu_available': True}
```

## Summary

The Setup Environment feature provides:
- ✅ One-click automated setup
- ✅ Real-time progress monitoring
- ✅ Visual status indicators
- ✅ Error handling and recovery
- ✅ Reinstall capability
- ✅ GPU verification
- ✅ No manual terminal work required

**Result**: Users can go from fresh RunPod pod to running pipelines in minutes, with full visibility into the setup process.
