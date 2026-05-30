# SSH Connection to RunPod - Getting Started

## 🎯 What You Need to Know

Your application connects to RunPod instances via SSH. RunPod uses **two connection types**:

1. **Proxy-based** (most common): `pod-id.proxy.runpod.net` on high port (14441, 15522, etc.)
2. **Direct IP** (less common): `74.82.29.209` on port 22

**Your app supports both automatically!**

---

## ⚡ Quick Start (3 Steps)

### 1. Generate SSH Key

```bash
ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -N ""
```

### 2. Add Public Key to RunPod

```bash
# Copy public key
cat ~/.ssh/runpod_ed25519.pub

# Add to RunPod:
# https://runpod.io → Settings → SSH Keys → Add SSH Key
```

### 3. Get Connection Details

```bash
# Go to RunPod Console:
# Pods → Your Pod → Connect → Copy SSH command

# Example:
# ssh -i key -p 14441 root@abc123.proxy.runpod.net

# Extract:
# Host: abc123.proxy.runpod.net
# Port: 14441
# Username: root
```

---

## 🧪 Test Your Connection

### Option 1: Automated Test (Recommended)

```bash
# Windows
quick_start.bat

# Linux/Mac
chmod +x quick_start.sh
./quick_start.sh
```

### Option 2: Manual Test

```bash
python test_ssh_connection.py
```

### Option 3: Direct SSH

```bash
ssh -i ~/.ssh/runpod_ed25519 -p <port> root@<host>
```

---

## 🖥️ Connect via Dashboard

1. **Start backend**:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Start frontend** (new terminal):
   ```bash
   cd frontend
   npm run dev
   ```

3. **Open dashboard**: http://localhost:3000

4. **Fill in connection form**:
   - SSH Host: `abc123.proxy.runpod.net` (from RunPod Console)
   - SSH Port: `14441` (from RunPod Console)
   - SSH Username: `root`
   - SSH Private Key: Upload or paste

5. **Click "Test Connection"** → **Click "Connect"**

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| **`RUNPOD_SSH_QUICKSTART.md`** | 5-minute setup guide |
| **`docs/RUNPOD_SSH_SETUP.md`** | Complete setup instructions |
| **`docs/SSH_CONNECTION_FLOW.md`** | Visual diagrams |
| **`SSH_CONNECTION_HELP.md`** | Troubleshooting guide |
| **`TROUBLESHOOT.md`** | Quick reference |
| **`SSH_SETUP_COMPLETE.md`** | Full feature overview |

---

## 🐛 Troubleshooting

| Problem | Quick Fix |
|---------|-----------|
| Connection timeout | Check pod is running (green status in RunPod) |
| Authentication failed | Verify public key is added to RunPod account |
| Invalid key format | Copy entire key including `-----BEGIN` and `-----END` |
| Wrong host/port | Copy from RunPod Console → Connect → SSH command |

**Detailed help**: Run `python test_ssh_connection.py` for diagnostics

---

## 🔐 Security

- ✅ Private keys stored in **session memory only**
- ✅ **Never saved** to disk or database
- ✅ **Cleared** on disconnect/logout
- ✅ Supports RSA, Ed25519, ECDSA keys

---

## 💡 Key Points

1. **Host can be hostname OR IP** - App supports both
2. **Port is often NOT 22** - RunPod uses high ports for proxy
3. **Copy from RunPod Console** - Don't guess connection details
4. **Test before connecting** - Use test script or manual SSH
5. **Add key to account** - Public key in RunPod settings works for all pods

---

## 🚀 Ready to Go!

```bash
# 1. Generate key
ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -N ""

# 2. Add public key to RunPod
cat ~/.ssh/runpod_ed25519.pub

# 3. Test connection
python test_ssh_connection.py

# 4. Start app and connect!
```

**For detailed instructions, see `RUNPOD_SSH_QUICKSTART.md`**

---

**Questions?** Check `SSH_CONNECTION_HELP.md` for comprehensive troubleshooting.
