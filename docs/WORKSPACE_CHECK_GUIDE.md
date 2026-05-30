# Workspace Check Guide

## 🔍 Issue: False Positive Installation Check

You're seeing "Environment is already set up!" but the `/workspace/deep-image-matching` directory doesn't actually exist.

## 🛠️ Fixes Applied

### 1. Improved Detection Logic

**Updated** `backend/app/setup.py`:
- Changed from simple string matching to actual directory checks
- Added double verification with `ls -la` command
- Now shows actual workspace contents during setup
- Added detailed verification results

### 2. Added Debug Endpoint

**New endpoint**: `GET /api/setup/debug`

Returns:
- Actual workspace listing
- DIM directory check result
- Subdirectories check result
- Exit codes for all commands

### 3. Enhanced Setup Flow

Now shows:
- Current workspace contents before setup
- Detailed verification after setup
- Final workspace listing
- Clear indication if verification fails

---

## 🧪 How to Check Your Workspace

### Option 1: Use the Debug Endpoint

1. **Start backend**:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Connect to your RunPod instance** in the dashboard

3. **Open in browser**:
   ```
   http://localhost:8000/api/setup/debug
   ```

4. **Check the output** - it will show:
   - Actual workspace listing
   - Whether DIM directory exists
   - Whether subdirectories exist

### Option 2: Use the Check Script

```bash
python check_workspace.py
```

This will:
1. Connect to your RunPod instance
2. Show workspace contents
3. Check if deep-image-matching exists
4. Check if subdirectories exist
5. Show disk usage
6. List installed Python packages

### Option 3: Manual SSH Check

```bash
# Connect to your pod
ssh -i ~/.ssh/your_key -p <port> root@<host>

# Check workspace
ls -la /workspace/

# Check DIM specifically
ls -la /workspace/deep-image-matching/

# Check subdirectories
ls -la /workspace/images /workspace/yaml /workspace/runs
```

---

## 🔧 How to Actually Install

### Method 1: Force Reinstall (Recommended)

1. Go to dashboard
2. Click **"Setup Environment"** button
3. Check the **"Reinstall"** checkbox (if available)
4. Click **"Start Setup"**
5. Watch the logs - you should see:
   ```
   Current /workspace contents:
   (actual listing)
   ---
   Deep Image Matching: ❌ Not Found
   Workspace directories: ❌ Not Found
   ---
   Environment needs setup. Proceeding with installation...
   ```

### Method 2: Manual Installation via SSH

```bash
# SSH into your pod
ssh -i ~/.ssh/your_key -p <port> root@<host>

# Run installation manually
cd /workspace

# Update system
apt update && apt install -y git unzip screen python3-pip

# Clone repository
git clone https://github.com/3DOM-FBK/deep-image-matching.git

# Install
cd deep-image-matching
pip install -e .
pip install pycolmap

# Create directories
mkdir -p /workspace/images
mkdir -p /workspace/yaml
mkdir -p /workspace/runs

# Verify
ls -la /workspace/
```

---

## 🐛 Why Was It Showing False Positive?

### Old Check Logic (Broken)

```python
result = await connection_manager.execute_command(
    "test -d /workspace/deep-image-matching && echo 'exists' || echo 'not_exists'"
)
dim_installed = "exists" in result.get("stdout", "").strip()
```

**Problem**: The string "exists" might appear in error messages or other output, causing false positives.

### New Check Logic (Fixed)

```python
# Check with ls command (fails if directory doesn't exist)
result = await connection_manager.execute_command(
    "ls -la /workspace/deep-image-matching 2>&1"
)
dim_installed = result.get("success", False) and result.get("exit_status") == 0

# Double check with test command
if dim_installed:
    result2 = await connection_manager.execute_command(
        "test -d /workspace/deep-image-matching && echo 'YES' || echo 'NO'"
    )
    dim_installed = "YES" in result2.get("stdout", "")
```

**Better**: Uses exit codes and explicit YES/NO checks.

---

## 📊 What You Should See Now

### Before Installation

```
Connecting to setup service...
Connected to setup service...
Starting environment setup...
---
Checking current workspace status...
Current /workspace contents:
  total 8
  drwxr-xr-x 2 root root 4096 May 12 10:00 .
  drwxr-xr-x 1 root root 4096 May 12 09:00 ..
---
Checking environment status...
Deep Image Matching: ❌ Not Found
Workspace directories: ❌ Not Found
GPU: ✅ Available
---
Environment needs setup. Proceeding with installation...
```

### During Installation

```
Creating setup script...
Executing setup script...
This may take several minutes...
---
===== STARTING SETUP =====
Updating system packages...
Cloning Deep Image Matching repository...
Installing Deep Image Matching...
(lots of pip output)
===== SETUP COMPLETE =====
---
Verifying installation...
```

### After Installation

```
Verification Results:
  ✅ Deep Image Matching directory found
  ✅ Workspace directories created
  ✅ GPU Available
---
Final /workspace contents:
  total 20
  drwxr-xr-x 5 root root 4096 May 12 10:05 .
  drwxr-xr-x 1 root root 4096 May 12 09:00 ..
  drwxr-xr-x 8 root root 4096 May 12 10:05 deep-image-matching
  drwxr-xr-x 2 root root 4096 May 12 10:05 images
  drwxr-xr-x 2 root root 4096 May 12 10:05 yaml
  drwxr-xr-x 2 root root 4096 May 12 10:05 runs
---
🎉 Environment setup completed successfully!
```

---

## 🚨 Troubleshooting

### Issue: Still Shows "Already Installed" But It's Not

**Solution**: The check might be cached. Try:
1. Disconnect from RunPod
2. Reconnect
3. Try setup again with "Reinstall" option

### Issue: Installation Fails with Permission Errors

**Solution**: Check if you're connected as root:
```bash
whoami  # Should return "root"
```

If not root, reconnect with username "root".

### Issue: Installation Fails with "No Space Left"

**Solution**: Check disk space:
```bash
df -h /workspace/
```

If full, clean up old files or use a pod with more storage.

### Issue: Git Clone Fails

**Solution**: Check internet connectivity:
```bash
ping -c 3 github.com
```

If fails, check pod network settings.

---

## 📝 Next Steps

1. **Check your workspace** using one of the methods above
2. **Run setup** with the improved detection
3. **Verify** the installation actually worked
4. **Report back** if you still see issues

---

## 🔗 Related Files

- `backend/app/setup.py` - Setup logic (updated)
- `backend/app/routes.py` - Debug endpoint (new)
- `check_workspace.py` - Diagnostic script (new)

---

**The improved detection should now accurately show whether Deep Image Matching is actually installed!** 🎯
