# Backend Setup Guide

## Problem
You're getting errors because:
1. Virtual environment path is `venv` not `.venv`
2. Python dependencies are not installed
3. Need to add `pyyaml` for new pipeline config system

## Solution - Step by Step

### Option 1: Use Existing Virtual Environment

```powershell
# Navigate to backend folder
cd backend

# Activate virtual environment (PowerShell)
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try activating again
.\venv\Scripts\Activate.ps1

# Install missing dependency
pip install pyyaml

# Start the server
uvicorn app.main:app --reload
```

### Option 2: Create Fresh Virtual Environment

```powershell
# Navigate to backend folder
cd backend

# Remove old venv if it exists
Remove-Item -Recurse -Force venv

# Create new virtual environment
python -m venv venv

# Activate it (PowerShell)
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Install missing dependency for pipeline config
pip install pyyaml

# Start the server
uvicorn app.main:app --reload
```

### Option 3: Use System Python (Not Recommended)

```powershell
# Navigate to backend folder
cd backend

# Install dependencies globally
pip install -r requirements.txt
pip install pyyaml

# Start the server
python -m uvicorn app.main:app --reload
```

## Verify Installation

After setup, verify everything works:

```powershell
# Check Python version
python --version

# Check if uvicorn is installed
uvicorn --version

# Check if all packages are installed
pip list

# Start the server
uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using WatchFiles
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## Common Issues

### Issue 1: Execution Policy Error
```
.\venv\Scripts\Activate.ps1 : File cannot be loaded because running scripts is disabled
```

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue 2: Python Not Found
```
'python' is not recognized as an internal or external command
```

**Solution:**
- Install Python from https://www.python.org/downloads/
- Make sure to check "Add Python to PATH" during installation
- Or use `py` instead of `python`

### Issue 3: Module Not Found
```
ModuleNotFoundError: No module named 'yaml'
```

**Solution:**
```powershell
pip install pyyaml
```

### Issue 4: Port Already in Use
```
ERROR:    [Errno 10048] error while attempting to bind on address ('127.0.0.1', 8000)
```

**Solution:**
```powershell
# Use a different port
uvicorn app.main:app --reload --port 8001

# Or kill the process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

## Quick Commands Reference

```powershell
# Activate venv (PowerShell)
.\venv\Scripts\Activate.ps1

# Activate venv (CMD)
.\venv\Scripts\activate.bat

# Deactivate venv
deactivate

# Install dependencies
pip install -r requirements.txt

# Install single package
pip install pyyaml

# List installed packages
pip list

# Start server
uvicorn app.main:app --reload

# Start server on different port
uvicorn app.main:app --reload --port 8001

# Start server accessible from network
uvicorn app.main:app --reload --host 0.0.0.0
```

## Updated requirements.txt

The new pipeline config system requires `pyyaml`. Add it to requirements.txt:

```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
python-multipart==0.0.6
aiofiles==23.2.1
websockets==12.0
asyncssh==2.14.2
python-dotenv==1.0.0
pydantic==2.5.3
pydantic-settings==2.1.0
httpx==0.26.0
pyjwt[crypto]==2.8.0
cryptography==42.0.0
requests==2.31.0
pyyaml==6.0.1
```

## Success Checklist

- [ ] Virtual environment activated (you see `(venv)` in prompt)
- [ ] All dependencies installed (`pip list` shows all packages)
- [ ] PyYAML installed (`pip show pyyaml` shows version)
- [ ] Server starts without errors
- [ ] Can access http://127.0.0.1:8000/docs
- [ ] API endpoints respond correctly

## Next Steps

Once backend is running:
1. Test API: http://127.0.0.1:8000/docs
2. Test pipelines endpoint: http://127.0.0.1:8000/api/pipelines
3. Start frontend in another terminal
4. Test full application

---

**Need more help?** Check the error message and match it with the common issues above.
