# RunPod SSH Quick Start

## 🚀 5-Minute Setup

### 1️⃣ Generate SSH Key (One Time)

```bash
# Ed25519 (recommended)
ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -N ""

# OR RSA PEM (maximum compatibility)
ssh-keygen -t rsa -b 4096 -m PEM -f ~/.ssh/runpod_rsa.pem -N ""
```

### 2️⃣ Add Public Key to RunPod

```bash
# Copy public key
cat ~/.ssh/runpod_ed25519.pub
# or
cat ~/.ssh/runpod_rsa.pem.pub
```

Then:
1. Go to https://runpod.io → Settings → SSH Keys
2. Click "Add SSH Key"
3. Paste public key
4. Save

### 3️⃣ Get Connection Details

1. Go to RunPod → Pods → Your Pod
2. Click **Connect**
3. Copy the SSH command shown

Example:
```bash
ssh -i ~/.ssh/id_ed25519 -p 14441 root@abc123.proxy.runpod.net
```

Extract:
- **Host**: `abc123.proxy.runpod.net`
- **Port**: `14441`
- **Username**: `root`

### 4️⃣ Test Connection

```bash
# Test manually
ssh -i ~/.ssh/runpod_ed25519 -p 14441 root@abc123.proxy.runpod.net

# OR use test script
python test_ssh_connection.py
```

### 5️⃣ Connect in App

1. Start backend: `cd backend && uvicorn app.main:app --reload`
2. Start frontend: `cd frontend && npm run dev`
3. Open http://localhost:3000
4. Fill in connection form:
   - **SSH Host**: `abc123.proxy.runpod.net` (from step 3)
   - **SSH Port**: `14441` (from step 3)
   - **SSH Username**: `root`
   - **SSH Private Key**: Upload or paste private key
5. Click "Test Connection"
6. Click "Connect"

---

## 🔑 Key Points

✅ **Host can be**: IP address OR hostname (e.g., `pod-id.proxy.runpod.net`)  
✅ **Port is often NOT 22**: RunPod uses high ports (14441, 15522, etc.)  
✅ **No passphrase**: Keys must not have passphrases for automation  
✅ **Public key → RunPod**: Add to account settings  
✅ **Private key → App**: Upload or paste in dashboard  

---

## 🐛 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Connection timeout | Check pod is running (green status) |
| Authentication failed | Verify public key is in RunPod |
| Invalid key format | Copy entire key including header/footer |
| Wrong host/port | Copy from RunPod Console → Connect |

---

## 📚 Full Documentation

- **Detailed Setup**: `docs/RUNPOD_SSH_SETUP.md`
- **Troubleshooting**: `TROUBLESHOOT.md`
- **Test Script**: `python test_ssh_connection.py`

---

**That's it! You're ready to connect. 🎉**
