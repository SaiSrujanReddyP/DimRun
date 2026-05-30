# RunPod Connection Guide

## 🎯 Overview

The RunPod Connection panel allows you to dynamically connect to your RunPod GPU instances without hardcoding SSH credentials. This provides flexibility to switch between different pods and enhanced security by storing credentials only in session memory.

## ✨ Features

### Connection Management
- ✅ **Dynamic Connection** - Connect to any RunPod instance on-the-fly
- ✅ **Test Connection** - Verify credentials before connecting
- ✅ **Status Indicator** - Real-time connection status (🔴 🟡 🟢)
- ✅ **Session Storage** - Credentials stored in memory only (never persisted)
- ✅ **Auto-Reconnect** - Maintains connection during session

### Quick Actions
- ✅ **Check GPU** - View nvidia-smi output
- ✅ **Open Jupyter Lab** - Launch Jupyter in new tab
- ✅ **Open Web Terminal** - Access web-based terminal
- ✅ **Disconnect** - Safely close connection

### Security
- ✅ **No Persistence** - Private keys never saved to disk
- ✅ **Masked Input** - Private key hidden by default
- ✅ **Session Only** - Credentials cleared on disconnect

## 📋 How to Use

### Step 1: Get RunPod SSH Details

1. **Log in to RunPod:**
   - Go to https://runpod.io
   - Navigate to your Pods

2. **Start your GPU Pod:**
   - Click on your pod
   - Wait for it to start

3. **Get Connection Details:**
   - **Pod Public IP**: Found in pod details (e.g., `74.82.29.209`)
   - **SSH Port**: Usually shown as `SSH over exposed TCP` (e.g., `14441`)
   - **SSH Username**: Default is `root`
   - **SSH Private Key**: Download from RunPod or use your own

### Step 2: Connect in Dashboard

1. **Sign in to Dashboard:**
   - Go to http://localhost:3000
   - Sign in with your account
   - Navigate to dashboard

2. **Fill in Connection Details:**
   ```
   Pod Public IP Address: 74.82.29.209
   SSH Port: 14441
   SSH Username: root
   SSH Private Key: [paste or upload .pem file]
   ```

3. **Test Connection (Recommended):**
   - Click "🧪 Test Connection"
   - Wait for validation
   - Check results:
     - ✅ SSH connection successful
     - ✅ /workspace directory found
     - ✅ GPU detected
     - ⚠️ DIM installed (or not)

4. **Connect:**
   - Click "🔌 Connect"
   - Wait for status to change to 🟢 Connected
   - You're ready to use the pipeline!

### Step 3: Use the Pipeline

Once connected:
1. **Setup Environment** (first time only)
   - Click "Setup Environment"
   - Wait for installation to complete

2. **Upload Dataset**
   - Drag & drop ZIP file
   - Or click to browse

3. **Configure Pipeline**
   - Select pipeline type
   - Choose strategy
   - Set quality

4. **Run Pipeline**
   - Click "Run Pipeline"
   - Monitor logs in real-time
   - Download results when complete

## 🔧 Connection Details

### Pod Public IP Address
- **Format**: IPv4 address (e.g., `74.82.29.209`)
- **Where to find**: RunPod pod details page
- **Example**: `74.82.29.209`

### SSH Port
- **Default**: `22` (standard SSH)
- **RunPod**: Usually a high port like `14441`, `15522`, etc.
- **Where to find**: RunPod pod details, look for "SSH over exposed TCP"
- **Example**: `14441`

### SSH Username
- **Default**: `root`
- **RunPod**: Always `root`
- **Don't change** unless you know what you're doing

### SSH Private Key
- **Format**: PEM format RSA private key
- **Upload**: Click "Upload SSH Key" and select `.pem` file
- **Paste**: Or paste the key directly into the textarea
- **Example**:
  ```
  -----BEGIN RSA PRIVATE KEY-----
  MIIEpAIBAAKCAQEA...
  ...
  -----END RSA PRIVATE KEY-----
  ```

## 🧪 Test Connection Results

When you click "Test Connection", the system checks:

### ✅ SSH Connection
- Verifies credentials are correct
- Checks network connectivity
- Confirms SSH service is running

### ✅ Workspace Directory
- Checks if `/workspace` exists
- Verifies write permissions
- Confirms RunPod environment

### ✅ GPU Detection
- Runs `nvidia-smi`
- Shows GPU model name
- Confirms CUDA is available

### ⚠️ DIM Installation
- Checks if Deep Image Matching is installed
- Shows warning if not installed
- Suggests running "Setup Environment"

## 🎮 Quick Actions

### Check GPU
- **Button**: "🎮 Check GPU"
- **Action**: Runs `nvidia-smi` on the pod
- **Output**: Shows GPU utilization, memory, temperature
- **Use**: Monitor GPU before/during pipeline execution

### Open Jupyter Lab
- **Button**: "📓 Open Jupyter Lab"
- **Action**: Opens `http://<pod-ip>:8888` in new tab
- **Use**: Interactive Python development, data exploration
- **Note**: Jupyter must be running on the pod

### Open Web Terminal
- **Button**: "💻 Open Web Terminal"
- **Action**: Opens `http://<pod-ip>:7681` in new tab
- **Use**: Command-line access via browser
- **Note**: Terminal service must be running on the pod

### Disconnect
- **Button**: "🔌 Disconnect"
- **Action**: Closes SSH connection, clears credentials
- **Use**: When switching pods or ending session
- **Security**: Always disconnect when done

## 🔒 Security Considerations

### Private Key Storage
- ✅ **Session Memory Only** - Keys stored in RAM, never on disk
- ✅ **No Database** - Keys never saved to any database
- ✅ **Cleared on Disconnect** - Keys removed when you disconnect
- ✅ **Cleared on Logout** - Keys removed when you sign out
- ✅ **Cleared on Close** - Keys removed when you close browser

### Best Practices
1. **Use Dedicated Keys** - Create separate SSH keys for this app
2. **Rotate Keys** - Change keys periodically
3. **Disconnect When Done** - Always disconnect after use
4. **Don't Share Keys** - Never share your private keys
5. **Use Strong Keys** - Use 2048-bit or 4096-bit RSA keys

### What's NOT Stored
- ❌ Private keys (never persisted)
- ❌ Passwords (not used)
- ❌ Session tokens (cleared on disconnect)
- ❌ Connection history (not tracked)

### What IS Stored
- ✅ User account info (Clerk manages this)
- ✅ Pipeline run history (run IDs, status)
- ✅ Uploaded files (temporarily, in uploads folder)
- ✅ Results (temporarily, in results folder)

## 🐛 Troubleshooting

### "SSH connection failed"

**Possible Causes:**
- Incorrect IP address
- Wrong SSH port
- Invalid private key
- Pod is stopped
- Network firewall blocking connection

**Solutions:**
1. Verify pod is running in RunPod dashboard
2. Double-check IP address and port
3. Ensure private key matches the public key on pod
4. Try "Test Connection" to see detailed error
5. Check if your network allows outbound SSH connections

### "Connected but /workspace not found"

**Cause:** Not a RunPod instance or custom configuration

**Solution:**
- Verify you're connecting to a RunPod GPU pod
- Check if pod has custom configuration
- Contact RunPod support if issue persists

### "GPU not detected"

**Possible Causes:**
- Pod doesn't have GPU
- NVIDIA drivers not installed
- GPU not initialized

**Solutions:**
1. Verify pod has GPU in RunPod dashboard
2. Try restarting the pod
3. Check pod template includes GPU drivers
4. Contact RunPod support

### "Test connection timeout"

**Possible Causes:**
- Pod is starting up
- Network latency
- Firewall blocking connection

**Solutions:**
1. Wait 30 seconds and try again
2. Check pod status in RunPod dashboard
3. Verify your network connection
4. Try from different network if possible

### "Private key format error"

**Possible Causes:**
- Key is not in PEM format
- Key is encrypted with passphrase
- Key file is corrupted

**Solutions:**
1. Ensure key is in PEM format (starts with `-----BEGIN RSA PRIVATE KEY-----`)
2. If key has passphrase, remove it:
   ```bash
   openssl rsa -in encrypted_key.pem -out decrypted_key.pem
   ```
3. Re-download key from RunPod
4. Generate new key pair if needed

## 💡 Tips & Tricks

### Faster Connection
1. Keep pod running (don't stop/start frequently)
2. Use "Test Connection" before "Connect"
3. Save connection details in a secure password manager

### Multiple Pods
1. Disconnect from current pod
2. Enter new pod details
3. Connect to new pod
4. Switch between pods as needed

### Jupyter Lab Access
- Default port: `8888`
- URL format: `http://<pod-ip>:8888`
- Token: Usually not required on RunPod
- Use for: Data exploration, debugging, visualization

### Web Terminal Access
- Default port: `7681`
- URL format: `http://<pod-ip>:7681`
- Use for: Command-line operations, file management

### GPU Monitoring
- Run "Check GPU" before starting pipeline
- Monitor GPU memory usage
- Check temperature during long runs
- Verify GPU is not already in use

## 📊 Connection Status Indicators

### 🔴 Not Connected
- **Meaning**: No active connection
- **Actions Available**: Connect, Test Connection
- **Pipeline**: Cannot run (disabled)

### 🟡 Connecting...
- **Meaning**: Connection in progress
- **Actions Available**: None (wait)
- **Pipeline**: Cannot run (disabled)

### 🟢 Connected
- **Meaning**: Active SSH connection
- **Actions Available**: Disconnect, Check GPU, Open Jupyter, Open Terminal
- **Pipeline**: Can run (enabled)

## 🔄 Connection Lifecycle

```
1. User enters credentials
   ↓
2. Click "Test Connection" (optional but recommended)
   ↓
3. System validates credentials
   ↓
4. Click "Connect"
   ↓
5. Status changes to 🟢 Connected
   ↓
6. User can now:
   - Setup environment
   - Upload datasets
   - Run pipelines
   - Check GPU
   - Open Jupyter/Terminal
   ↓
7. Click "Disconnect" when done
   ↓
8. Credentials cleared from memory
   ↓
9. Status changes to 🔴 Not Connected
```

## 🚀 Advanced Usage

### Using Custom SSH Keys

1. **Generate Key Pair:**
   ```bash
   ssh-keygen -t rsa -b 4096 -f runpod_key
   ```

2. **Add Public Key to RunPod:**
   - Copy content of `runpod_key.pub`
   - Add to RunPod pod's authorized_keys

3. **Use Private Key:**
   - Upload `runpod_key` (without .pub extension)
   - Or paste content into textarea

### Automating Connection (Future Feature)

Currently, you must manually connect each session. Future versions may include:
- Connection profiles (save multiple pod configs)
- Auto-reconnect on page refresh
- Remember last used pod (optional)

## 📚 Related Documentation

- **Setup Guide**: `AUTH_SETUP_GUIDE.md`
- **Quick Reference**: `QUICK_REFERENCE.md`
- **Main README**: `README.md`
- **RunPod Docs**: https://docs.runpod.io

## ❓ FAQ

### Q: Are my SSH keys stored permanently?
**A:** No. Keys are stored in session memory only and cleared when you disconnect or close the browser.

### Q: Can I save connection profiles?
**A:** Not yet. This feature is planned for a future release.

### Q: What happens if connection drops during pipeline execution?
**A:** The pipeline continues running on RunPod. You can reconnect and check status.

### Q: Can I connect to non-RunPod servers?
**A:** Technically yes, but the app is optimized for RunPod. Some features may not work on other servers.

### Q: Do I need to disconnect before closing the browser?
**A:** Not required, but recommended for security. Credentials are cleared automatically on browser close.

### Q: Can multiple users connect to the same pod?
**A:** Yes, but be careful not to interfere with each other's work. Each user has their own session.

### Q: What if I forget to disconnect?
**A:** The connection will timeout after inactivity. Credentials are cleared from memory when session ends.

---

**Status**: ✅ RunPod Connection feature fully implemented

**Version**: 2.1.0

**Last Updated**: April 24, 2026
