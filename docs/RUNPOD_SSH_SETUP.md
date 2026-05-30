# RunPod SSH Connection Setup Guide

## 🎯 Overview

This guide explains how to properly set up SSH access to your RunPod instance and connect it to the application.

## 📋 Understanding RunPod SSH

RunPod uses **two types of SSH connections**:

### 1. Proxy-Based Connection (Most Common)
```bash
ssh -i ~/.ssh/id_ed25519 -p <port> root@<pod-id>.proxy.runpod.net
```
- **Host**: `<pod-id>.proxy.runpod.net` (hostname)
- **Port**: High port number (e.g., `14441`, `15522`)
- **Username**: `root`

### 2. Direct Public IP (Less Common)
```bash
ssh -i ~/.ssh/id_ed25519 root@<public-ip> -p 22
```
- **Host**: Public IP address (e.g., `74.82.29.209`)
- **Port**: Usually `22` (standard SSH)
- **Username**: `root`

**Important**: Don't assume you have a public IP! Most RunPod pods use proxy-based connections.

---

## 🔑 Step 1: Generate SSH Key Pair

### Option A: Ed25519 (Recommended - Modern & Secure)

```bash
ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -C "runpod-access"
```

**Output:**
- Private key: `~/.ssh/runpod_ed25519`
- Public key: `~/.ssh/runpod_ed25519.pub`

### Option B: RSA PEM (Maximum Compatibility)

```bash
ssh-keygen -t rsa -b 4096 -m PEM -f ~/.ssh/runpod_rsa.pem -C "runpod-access"
```

**Output:**
- Private key: `~/.ssh/runpod_rsa.pem`
- Public key: `~/.ssh/runpod_rsa.pem.pub`

**Important**: 
- Don't set a passphrase (press Enter when prompted)
- If you already have a key with a passphrase, remove it:
  ```bash
  ssh-keygen -p -f ~/.ssh/runpod_rsa.pem -N ""
  ```

---

## 📤 Step 2: Add Public Key to RunPod

### Method 1: Account-Level SSH Keys (Recommended)

1. Go to https://runpod.io
2. Click your profile → **Settings**
3. Navigate to **SSH Keys** section
4. Click **Add SSH Key**
5. Copy your **public key**:
   ```bash
   cat ~/.ssh/runpod_ed25519.pub
   # or
   cat ~/.ssh/runpod_rsa.pem.pub
   ```
6. Paste the public key and give it a name
7. Save

**Benefit**: This key will be automatically added to all new pods you create.

### Method 2: Per-Pod SSH Key (Template/Environment Variable)

When creating a pod:
1. Go to **Advanced Options**
2. Add environment variable:
   ```
   SSH_PUBLIC_KEY=ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAA... runpod-access
   ```
3. Deploy pod

---

## 🔌 Step 3: Get SSH Connection Details

### From RunPod Console

1. Go to https://runpod.io
2. Navigate to **Pods**
3. Click on your running pod
4. Click **Connect** button
5. Look for the **SSH** section

You'll see a command like:
```bash
ssh -i ~/.ssh/id_ed25519 -p 14441 root@abc123xyz.proxy.runpod.net
```

**Extract these details:**
- **Host**: `abc123xyz.proxy.runpod.net` (or IP address)
- **Port**: `14441` (or whatever port is shown)
- **Username**: `root`

---

## 🧪 Step 4: Test SSH Connection Manually

Before using the application, test the connection manually:

```bash
ssh -i ~/.ssh/runpod_ed25519 -p <port> root@<host>
```

**Example:**
```bash
ssh -i ~/.ssh/runpod_ed25519 -p 14441 root@abc123xyz.proxy.runpod.net
```

**If successful**, you should see:
```
Welcome to Ubuntu 22.04.3 LTS (GNU/Linux 5.15.0-91-generic x86_64)
root@abc123xyz:~#
```

**If it fails**, check:
- ✅ Pod is running (green status in RunPod)
- ✅ Public key is added to RunPod
- ✅ Host and port are correct
- ✅ Private key file exists and has correct permissions

---

## 🖥️ Step 5: Connect via Application

### 5.1 Start Backend

```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start server
uvicorn app.main:app --reload
```

Backend runs on: http://localhost:8000

### 5.2 Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on: http://localhost:3000

### 5.3 Connect in Dashboard

1. Open http://localhost:3000
2. Sign in
3. Go to **Dashboard**
4. Fill in **RunPod Connection** form:

   **SSH Host (IP or Hostname):**
   ```
   abc123xyz.proxy.runpod.net
   ```
   (or IP address like `74.82.29.209`)

   **SSH Port:**
   ```
   14441
   ```
   (from RunPod SSH command)

   **SSH Username:**
   ```
   root
   ```

   **SSH Private Key:**
   - Click "Upload SSH Key" and select your private key file
   - OR paste the private key content:
     ```bash
     cat ~/.ssh/runpod_ed25519
     # or
     cat ~/.ssh/runpod_rsa.pem
     ```

5. Click **🧪 Test Connection** (recommended)
   - Verifies credentials
   - Checks workspace, GPU, and DIM installation

6. Click **🔌 Connect**
   - Status should change to 🟢 Connected

---

## 🔍 Troubleshooting

### Issue 1: "Connection timeout"

**Cause**: Cannot reach the pod

**Solutions:**
1. Verify pod is **running** (green status in RunPod)
2. Check host and port are correct (copy from RunPod Console)
3. Wait 1-2 minutes if pod just started
4. Try from different network (corporate firewalls may block)

### Issue 2: "Authentication failed"

**Cause**: Private key doesn't match public key on server

**Solutions:**
1. Verify you added the **public key** to RunPod
2. Ensure you're using the matching **private key**
3. Check key has no passphrase:
   ```bash
   ssh-keygen -p -f ~/.ssh/runpod_ed25519 -N ""
   ```
4. Regenerate key pair if needed

### Issue 3: "Invalid private key format"

**Cause**: Key format is not supported or incomplete

**Solutions:**
1. Ensure you copied the **entire key**:
   ```
   -----BEGIN OPENSSH PRIVATE KEY-----
   (all lines)
   -----END OPENSSH PRIVATE KEY-----
   ```
2. Use "Upload SSH Key" button instead of copy/paste
3. Generate new key in PEM format:
   ```bash
   ssh-keygen -t rsa -b 4096 -m PEM -f runpod_rsa.pem
   ```

### Issue 4: "Host key verification failed"

**Cause**: SSH host key changed (common with RunPod proxy)

**Solution:**
```bash
ssh-keygen -R <host>
# or remove the line from ~/.ssh/known_hosts
```

The application automatically disables host key checking for convenience.

---

## 🔐 Security Best Practices

### 1. Use Dedicated Keys
Create separate SSH keys for RunPod (don't reuse your GitHub/GitLab keys):
```bash
ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -C "runpod-only"
```

### 2. No Passphrases for Automation
For automated connections, keys must not have passphrases. Store them securely:
- Linux/Mac: `chmod 600 ~/.ssh/runpod_ed25519`
- Windows: Use file permissions to restrict access

### 3. Rotate Keys Periodically
Generate new keys every few months:
1. Generate new key pair
2. Add new public key to RunPod
3. Test with new key
4. Remove old public key from RunPod
5. Delete old private key

### 4. Session-Only Storage
The application stores private keys in **session memory only**:
- ✅ Never saved to disk
- ✅ Never saved to database
- ✅ Cleared on disconnect
- ✅ Cleared on logout

---

## 📚 Key Format Reference

### Ed25519 Private Key (OpenSSH Format)
```
-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAAAMwAAAAtzc2gtZW
QyNTUxOQAAACBqxxx...
-----END OPENSSH PRIVATE KEY-----
```

### Ed25519 Public Key
```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIGrHxx... runpod-access
```

### RSA Private Key (PEM Format)
```
-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
-----END RSA PRIVATE KEY-----
```

### RSA Public Key
```
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQC... runpod-access
```

**Important**: 
- Application needs the **private key** (begins with `-----BEGIN`)
- RunPod needs the **public key** (begins with `ssh-ed25519` or `ssh-rsa`)

---

## 🚀 Quick Reference

### Generate Key
```bash
ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -N ""
```

### View Public Key
```bash
cat ~/.ssh/runpod_ed25519.pub
```

### View Private Key
```bash
cat ~/.ssh/runpod_ed25519
```

### Test Connection
```bash
ssh -i ~/.ssh/runpod_ed25519 -p <port> root@<host>
```

### Get Connection Details
RunPod Console → Pods → Your Pod → Connect → SSH

---

## 💡 Pro Tips

1. **Save SSH command**: Copy the full SSH command from RunPod Console for reference

2. **Test manually first**: Always test `ssh` command in terminal before using the app

3. **Use account-level keys**: Add public key to RunPod account settings for all pods

4. **Check pod status**: Ensure pod is running (green) before connecting

5. **Copy entire key**: When pasting private key, include header and footer lines

6. **Use upload button**: If copy/paste fails, use "Upload SSH Key" button

7. **Keep terminal open**: Watch backend logs for detailed error messages

---

## ❓ FAQ

**Q: Can I use my existing SSH key?**  
A: Yes, if it's RSA or Ed25519 without a passphrase.

**Q: Do I need a public IP?**  
A: No! Most RunPod pods use proxy hostnames (e.g., `pod-id.proxy.runpod.net`).

**Q: What if the port is not 22?**  
A: That's normal! RunPod proxy connections use high ports (14441, 15522, etc.).

**Q: Can I connect to multiple pods?**  
A: Yes, disconnect from current pod and connect to another with different details.

**Q: Is my private key stored?**  
A: No, it's kept in session memory only and cleared when you disconnect.

**Q: What if I see "Connection refused"?**  
A: Check pod is running, verify host/port, and ensure public key is added to RunPod.

---

## 📖 Additional Resources

- **RunPod Documentation**: https://docs.runpod.io
- **SSH Key Guide**: https://www.ssh.com/academy/ssh/keygen
- **Troubleshooting**: See `TROUBLESHOOT.md`
- **Test Script**: Run `python test_ssh_connection.py`

---

**Ready to connect? Follow the steps above and you'll be running pipelines in no time! 🚀**
