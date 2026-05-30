# ✅ SSH Connection Setup - Complete Guide

## 🎉 What's Been Updated

Your application now properly supports **RunPod's SSH connection patterns**:

✅ **Proxy-based connections** (e.g., `pod-id.proxy.runpod.net`)  
✅ **Direct IP connections** (e.g., `74.82.29.209`)  
✅ **Custom ports** (14441, 15522, etc.)  
✅ **Multiple key formats** (RSA PEM, Ed25519, ECDSA)  
✅ **Session-only key storage** (never persisted)  

---

## 📁 New Files Created

### Documentation
- **`docs/RUNPOD_SSH_SETUP.md`** - Complete setup guide
- **`docs/SSH_CONNECTION_FLOW.md`** - Visual flow diagrams
- **`RUNPOD_SSH_QUICKSTART.md`** - 5-minute quick start
- **`SSH_CONNECTION_HELP.md`** - Troubleshooting guide
- **`TROUBLESHOOT.md`** - Quick reference

### Tools
- **`test_ssh_connection.py`** - Interactive diagnostic script
- **`quick_start.sh`** - Automated setup (Linux/Mac)
- **`quick_start.bat`** - Automated setup (Windows)

### Updates
- **`frontend/src/components/RunPodConnection.tsx`** - Updated UI labels and hints

---

## 🚀 Quick Start (Choose One)

### Option 1: Automated (Recommended)

**Windows:**
```bash
quick_start.bat
```

**Linux/Mac:**
```bash
chmod +x quick_start.sh
./quick_start.sh
```

### Option 2: Manual

```bash
# 1. Generate SSH key
ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -N ""

# 2. Add public key to RunPod
cat ~/.ssh/runpod_ed25519.pub
# Copy and paste to RunPod → Settings → SSH Keys

# 3. Get connection details from RunPod Console
# Pods → Your Pod → Connect → Copy SSH command

# 4. Test connection
python test_ssh_connection.py

# 5. Start application
cd backend && uvicorn app.main:app --reload
cd frontend && npm run dev

# 6. Connect in dashboard at http://localhost:3000
```

---

## 🔑 How to Connect

### Step 1: Get SSH Details from RunPod

1. Go to https://runpod.io
2. Navigate to **Pods** → Your Pod
3. Click **Connect**
4. Copy the SSH command shown

Example:
```bash
ssh -i ~/.ssh/id_ed25519 -p 14441 root@abc123xyz.proxy.runpod.net
```

### Step 2: Extract Connection Info

From the SSH command above:
- **Host**: `abc123xyz.proxy.runpod.net`
- **Port**: `14441`
- **Username**: `root`
- **Private Key**: `~/.ssh/id_ed25519`

### Step 3: Enter in Dashboard

1. Open http://localhost:3000
2. Sign in
3. Go to Dashboard
4. Fill in **RunPod Connection** form:
   - **SSH Host**: `abc123xyz.proxy.runpod.net`
   - **SSH Port**: `14441`
   - **SSH Username**: `root`
   - **SSH Private Key**: Upload or paste private key
5. Click **🧪 Test Connection**
6. Click **🔌 Connect**

---

## 🔍 Understanding RunPod SSH

### Proxy-Based (Most Common)

```bash
ssh -i key -p 14441 root@abc123xyz.proxy.runpod.net
```

- **Host**: Hostname ending in `.proxy.runpod.net`
- **Port**: High number (14441, 15522, etc.)
- **Why**: RunPod uses a proxy for pods without public IPs

### Direct IP (Less Common)

```bash
ssh -i key root@74.82.29.209 -p 22
```

- **Host**: Public IP address
- **Port**: Usually 22 (standard SSH)
- **Why**: Pod has dedicated public IP

**Important**: Your application supports **both types** automatically!

---

## 🧪 Testing Your Connection

### Test 1: Manual SSH

```bash
ssh -i ~/.ssh/runpod_ed25519 -p <port> root@<host>
```

If this works, your SSH setup is correct.

### Test 2: Diagnostic Script

```bash
python test_ssh_connection.py
```

This will:
1. ✅ Validate key file exists
2. ✅ Check key format
3. ✅ Test key import
4. ✅ Test network connectivity
5. ✅ Attempt SSH connection
6. ✅ Run diagnostic commands
7. ✅ Provide specific error messages

### Test 3: Application Test

In the dashboard:
1. Fill in connection details
2. Click **🔑 Test Key Format** (validates key)
3. Click **🧪 Test Connection** (full test)
4. Click **🔌 Connect** (establish connection)

---

## 🔐 Security Features

### Private Key Storage
- ✅ **Session memory only** - Never saved to disk
- ✅ **No database** - Never persisted
- ✅ **Cleared on disconnect** - Removed from memory
- ✅ **Cleared on logout** - Session ends
- ✅ **Cleared on close** - Browser close

### Best Practices
1. **Dedicated keys** - Create separate keys for RunPod
2. **No passphrases** - Required for automation
3. **Rotate regularly** - Generate new keys periodically
4. **Account-level** - Add public key to RunPod account settings

---

## 🐛 Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Connection timeout | Pod not running or wrong host/port | Check pod status, verify host/port from RunPod Console |
| Authentication failed | Key mismatch | Verify public key is in RunPod, use matching private key |
| Invalid key format | Incomplete or wrong key | Copy entire key including header/footer |
| Permission denied | Wrong username or key | Use `root` username, check key has no passphrase |

**Detailed troubleshooting**: See `SSH_CONNECTION_HELP.md`

---

## 📚 Documentation Index

### Quick Start
- **`RUNPOD_SSH_QUICKSTART.md`** - 5-minute setup guide
- **`TROUBLESHOOT.md`** - Quick troubleshooting reference

### Detailed Guides
- **`docs/RUNPOD_SSH_SETUP.md`** - Complete setup instructions
- **`docs/SSH_CONNECTION_FLOW.md`** - Visual diagrams and flows
- **`SSH_CONNECTION_HELP.md`** - Comprehensive troubleshooting

### Tools
- **`test_ssh_connection.py`** - Interactive diagnostic tool
- **`quick_start.sh`** / **`quick_start.bat`** - Automated setup

### Original Docs
- **`docs/RUNPOD_CONNECTION_GUIDE.md`** - Original connection guide
- **`docs/SSH_KEY_TROUBLESHOOTING.md`** - Key format troubleshooting

---

## 💡 Pro Tips

1. **Always test manually first**
   ```bash
   ssh -i key -p port root@host
   ```

2. **Use the diagnostic script**
   ```bash
   python test_ssh_connection.py
   ```

3. **Copy from RunPod Console**
   - Don't guess host/port
   - Copy from Connect → SSH command

4. **Add key to account**
   - RunPod Settings → SSH Keys
   - Works for all pods automatically

5. **Keep backend logs visible**
   - Watch for detailed error messages
   - Helps diagnose connection issues

6. **Test key format first**
   - Click "Test Key Format" button
   - Validates before attempting connection

7. **Use upload button**
   - If copy/paste fails
   - Upload private key file directly

---

## 🎯 Next Steps

### 1. Generate SSH Key (if you haven't)
```bash
ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -N ""
```

### 2. Add Public Key to RunPod
```bash
cat ~/.ssh/runpod_ed25519.pub
```
Copy to RunPod → Settings → SSH Keys

### 3. Deploy/Start Pod
Ensure pod is running (green status)

### 4. Get Connection Details
RunPod Console → Pods → Your Pod → Connect

### 5. Test Connection
```bash
python test_ssh_connection.py
```

### 6. Connect via Dashboard
http://localhost:3000 → Dashboard → RunPod Connection

### 7. Run Pipelines! 🚀
Upload datasets, configure pipelines, process images

---

## ❓ Need Help?

### Quick Help
```bash
# Test connection
python test_ssh_connection.py

# Check documentation
cat RUNPOD_SSH_QUICKSTART.md

# Troubleshooting
cat TROUBLESHOOT.md
```

### Detailed Help
- **Setup Guide**: `docs/RUNPOD_SSH_SETUP.md`
- **Troubleshooting**: `SSH_CONNECTION_HELP.md`
- **Flow Diagrams**: `docs/SSH_CONNECTION_FLOW.md`

### Still Stuck?
1. Run `python test_ssh_connection.py` and save output
2. Check backend logs for errors
3. Verify pod is running in RunPod
4. Test manual SSH connection
5. Check firewall/network settings

---

## ✨ What's Different Now?

### Before
- ❌ Only supported direct IP connections
- ❌ Assumed port 22
- ❌ Limited error messages
- ❌ No diagnostic tools

### After
- ✅ Supports proxy-based connections
- ✅ Supports custom ports
- ✅ Detailed error messages
- ✅ Interactive diagnostic script
- ✅ Comprehensive documentation
- ✅ Visual flow diagrams
- ✅ Quick start guides

---

## 🎉 You're Ready!

Your application now fully supports RunPod's SSH connection patterns. Follow the quick start guide and you'll be running pipelines in minutes!

**Happy processing! 🚀**

---

**Last Updated**: 2026-05-12  
**Version**: 2.0 (RunPod SSH Support)
