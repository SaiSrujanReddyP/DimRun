# SSH Connection Flow Diagram

## 🔄 Complete Connection Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    1. SETUP (One Time)                          │
└─────────────────────────────────────────────────────────────────┘

    You                          RunPod
    │                              │
    │  Generate SSH Key Pair       │
    │  (Ed25519 or RSA)           │
    │                              │
    │  ssh-keygen -t ed25519      │
    │  ├─ Private Key (keep)      │
    │  └─ Public Key (share)      │
    │                              │
    │  Copy Public Key            │
    │  ─────────────────────────> │
    │                              │
    │                              │  Add to Account
    │                              │  SSH Keys
    │                              │
    │  ✅ Setup Complete          │
    │                              │


┌─────────────────────────────────────────────────────────────────┐
│                    2. DEPLOY POD                                │
└─────────────────────────────────────────────────────────────────┘

    You                          RunPod
    │                              │
    │  Create/Start Pod           │
    │  ─────────────────────────> │
    │                              │
    │                              │  Pod Starting...
    │                              │  ├─ Install SSH keys
    │                              │  ├─ Configure network
    │                              │  └─ Assign host/port
    │                              │
    │  Pod Ready! 🟢             │
    │  <───────────────────────── │
    │                              │
    │  Get Connection Details     │
    │  (Console → Connect)        │
    │  ─────────────────────────> │
    │                              │
    │  SSH Command                │
    │  <───────────────────────── │
    │  ssh -p 14441 root@         │
    │  abc123.proxy.runpod.net    │
    │                              │


┌─────────────────────────────────────────────────────────────────┐
│                    3. TEST CONNECTION                           │
└─────────────────────────────────────────────────────────────────┘

    You                          RunPod Pod
    │                              │
    │  Test SSH Manually          │
    │  ssh -i key -p 14441 ...    │
    │  ─────────────────────────> │
    │                              │
    │                              │  Verify Key
    │                              │  Check Auth
    │                              │
    │  ✅ Connected!              │
    │  <───────────────────────── │
    │                              │
    │  OR Run Test Script         │
    │  python test_ssh_connection.py
    │  ├─ Validate key format     │
    │  ├─ Test network            │
    │  ├─ Attempt connection      │
    │  └─ Run diagnostics         │
    │                              │


┌─────────────────────────────────────────────────────────────────┐
│                    4. CONNECT VIA APP                           │
└─────────────────────────────────────────────────────────────────┘

    Browser          Backend (FastAPI)      RunPod Pod
    │                      │                    │
    │  Fill Form          │                    │
    │  ├─ Host            │                    │
    │  ├─ Port            │                    │
    │  ├─ Username        │                    │
    │  └─ Private Key     │                    │
    │                      │                    │
    │  Click "Connect"    │                    │
    │  ──────────────────>│                    │
    │                      │                    │
    │                      │  Import Key        │
    │                      │  (AsyncSSH)        │
    │                      │                    │
    │                      │  SSH Connect       │
    │                      │  ─────────────────>│
    │                      │                    │
    │                      │                    │  Verify Key
    │                      │                    │  Authenticate
    │                      │                    │
    │                      │  ✅ Connected      │
    │                      │  <─────────────────│
    │                      │                    │
    │                      │  Test Commands     │
    │                      │  ├─ ls /workspace  │
    │                      │  ├─ nvidia-smi     │
    │                      │  └─ check DIM      │
    │                      │                    │
    │  🟢 Connected!      │                    │
    │  <──────────────────│                    │
    │                      │                    │


┌─────────────────────────────────────────────────────────────────┐
│                    5. USE PIPELINE                              │
└─────────────────────────────────────────────────────────────────┘

    Browser          Backend          RunPod Pod
    │                  │                  │
    │  Upload Dataset  │                  │
    │  ───────────────>│                  │
    │                  │                  │
    │                  │  Upload via SFTP │
    │                  │  ───────────────>│
    │                  │                  │
    │  Run Pipeline    │                  │
    │  ───────────────>│                  │
    │                  │                  │
    │                  │  Execute Command │
    │                  │  ───────────────>│
    │                  │                  │
    │                  │                  │  Run DIM
    │                  │                  │  Process Images
    │                  │                  │
    │                  │  Stream Logs     │
    │  <──────────────────────────────────│
    │  (WebSocket)     │                  │
    │                  │                  │
    │                  │  ✅ Complete     │
    │                  │  <───────────────│
    │                  │                  │
    │                  │  Download Results│
    │                  │  <───────────────│
    │                  │                  │
    │  Download        │                  │
    │  <───────────────│                  │
    │                  │                  │
```

---

## 🔐 Key Storage Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    KEY STORAGE                                  │
└─────────────────────────────────────────────────────────────────┘

    Your Computer              Backend              Database
    │                            │                     │
    │  Private Key              │                     │
    │  (in ~/.ssh/)             │                     │
    │                            │                     │
    │  Paste/Upload             │                     │
    │  ─────────────────────────>│                     │
    │                            │                     │
    │                            │  Store in Memory   │
    │                            │  (session only)    │
    │                            │                     │
    │                            │  ❌ NOT saved      │
    │                            │  ─────────────────>│
    │                            │     to database    │
    │                            │                     │
    │  Disconnect               │                     │
    │  ─────────────────────────>│                     │
    │                            │                     │
    │                            │  Clear Memory      │
    │                            │  (key deleted)     │
    │                            │                     │
    │  ✅ Key Never Persisted   │                     │
    │                            │                     │


    Public Key                 RunPod Account
    │                            │
    │  Copy from .pub file      │
    │                            │
    │  Add to Account           │
    │  ─────────────────────────>│
    │                            │
    │                            │  Store in Account
    │                            │  (all pods)
    │                            │
    │  ✅ Reused for All Pods   │
    │                            │
```

---

## 🌐 Connection Types

### Proxy-Based (Most Common)

```
    Your App                RunPod Proxy           Pod
    │                          │                    │
    │  Connect to             │                    │
    │  abc123.proxy.runpod.net│                    │
    │  port 14441             │                    │
    │  ───────────────────────>│                    │
    │                          │                    │
    │                          │  Forward to Pod   │
    │                          │  ─────────────────>│
    │                          │                    │
    │  <──────────────────────────────────────────>│
    │           Encrypted SSH Tunnel               │
    │                                               │
```

**Characteristics:**
- Host: `<pod-id>.proxy.runpod.net`
- Port: High number (14441, 15522, etc.)
- No public IP needed
- Works behind NAT/firewalls

### Direct IP (Less Common)

```
    Your App                          Pod
    │                                  │
    │  Connect to                     │
    │  74.82.29.209                   │
    │  port 22                        │
    │  ───────────────────────────────>│
    │                                  │
    │  <─────────────────────────────>│
    │      Direct SSH Connection      │
    │                                  │
```

**Characteristics:**
- Host: Public IP (e.g., `74.82.29.209`)
- Port: Usually 22
- Requires public IP assignment
- Direct connection

---

## 🔄 Authentication Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    SSH KEY AUTHENTICATION                       │
└─────────────────────────────────────────────────────────────────┘

    Client                          Server
    │                                 │
    │  1. Connect Request            │
    │  ──────────────────────────────>│
    │                                 │
    │                                 │  2. Send Challenge
    │  <──────────────────────────────│
    │                                 │
    │  3. Sign Challenge             │
    │     with Private Key           │
    │                                 │
    │  4. Send Signature             │
    │  ──────────────────────────────>│
    │                                 │
    │                                 │  5. Verify Signature
    │                                 │     with Public Key
    │                                 │
    │                                 │  6. Match? ✅
    │                                 │
    │  7. ✅ Authenticated           │
    │  <──────────────────────────────│
    │                                 │
    │  8. Establish Session          │
    │  <─────────────────────────────>│
    │                                 │
```

**Key Points:**
- Private key never leaves your machine
- Server only has public key
- Challenge-response proves you have private key
- No passwords needed

---

## 📊 Application Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    FULL STACK ARCHITECTURE                      │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────┐
    │   Browser    │
    │  (React/Next)│
    └──────┬───────┘
           │
           │ HTTP/WebSocket
           │
    ┌──────▼───────┐
    │   Backend    │
    │  (FastAPI)   │
    │              │
    │  ┌────────┐  │
    │  │AsyncSSH│  │
    │  │ Client │  │
    │  └────┬───┘  │
    └───────┼──────┘
            │
            │ SSH (port 14441)
            │
    ┌───────▼──────┐
    │  RunPod Pod  │
    │              │
    │  ┌────────┐  │
    │  │  DIM   │  │
    │  │Pipeline│  │
    │  └────────┘  │
    │              │
    │  ┌────────┐  │
    │  │  GPU   │  │
    │  └────────┘  │
    └──────────────┘
```

---

## 🎯 Summary

1. **Generate key pair** (one time)
2. **Add public key to RunPod** (account settings)
3. **Deploy pod** (keys auto-added)
4. **Get connection details** (Console → Connect)
5. **Test manually** (ssh command)
6. **Connect via app** (paste private key)
7. **Run pipelines** (upload, process, download)

**Security**: Private key stays in session memory, never persisted.

**Flexibility**: Works with both proxy and direct IP connections.

**Simplicity**: Same key works for all your RunPod pods.

---

For detailed instructions, see `docs/RUNPOD_SSH_SETUP.md`
