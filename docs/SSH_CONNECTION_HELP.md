# SSH Connection Troubleshooting Guide

## 🚨 Quick Diagnosis

Run this command to test your connection:

```bash
python test_ssh_connection.py
```

This script will:
- ✅ Validate your SSH key format
- ✅ Test network connectivity
- ✅ Attempt SSH connection
- ✅ Run diagnostic commands on the pod
- ✅ Provide specific error messages and solutions

## 📋 Common Connection Issues

### Issue 1: "Connection failed" or "Connection timeout"

**Symptoms:**
- Cannot connect to RunPod instance
- Connection times out after 30 seconds
- "Connection refused" error

**Checklist:**
1. ✅ Is your pod running?
   - Go to https://runpod.io
   - Check pod status (should be green/running)
   - If stopped, start the pod

2. ✅ Is the IP address correct?
   - Copy the **Pod Public IP** from RunPod dashboard
   - Example: `74.82.29.209`
   - NOT the internal IP

3. ✅ Is the SSH port correct?
   - Look for "SSH over exposed TCP" in RunPod
   - Example: `14441`, `15522`, etc.
   - NOT the default `22` (unless specified)

4. ✅ Can you reach the pod?
   ```bash
   # Test network connectivity
   telnet <pod-ip> <ssh-port>
   # or
   nc -zv <pod-ip> <ssh-port>
   ```

**Solutions:**
- Wait 1-2 minutes if pod just started
- Verify IP and port from RunPod dashboard
- Check your firewall/network settings
- Try from a different network

---

### Issue 2: "Authentication failed" or "Permission denied"

**Symptoms:**
- Connection reaches the server but is rejected
- "Permission denied (publickey)" error
- "Authentication failed" message

**Checklist:**
1. ✅ Is your private key correct?
   - Must be the PRIVATE key (not .pub file)
   - Should start with `-----BEGIN`
   - Should end with `-----END`

2. ✅ Does the key match the pod?
   - The public key must be in pod's `~/.ssh/authorized_keys`
   - RunPod usually sets this up automatically
   - If using custom key, you need to add it manually

3. ✅ Is the username correct?
   - RunPod default: `root`
   - Don't change unless you know what you're doing

4. ✅ Is the key encrypted?
   - Keys with passphrases won't work
   - Remove passphrase:
     ```bash
     ssh-keygen -p -f your_key -N ""
     ```

**Solutions:**
- Download the correct private key from RunPod
- Verify the key format (see Issue 3)
- Ensure username is `root`
- Remove key passphrase if present

---

### Issue 3: "Invalid private key format"

**Symptoms:**
- "Key import failed" error
- "Invalid key format" message
- "Could not parse private key" error

**Checklist:**
1. ✅ Does the key have header and footer?
   ```
   -----BEGIN RSA PRIVATE KEY-----
   (key content)
   -----END RSA PRIVATE KEY-----
   ```
   or
   ```
   -----BEGIN OPENSSH PRIVATE KEY-----
   (key content)
   -----END OPENSSH PRIVATE KEY-----
   ```

2. ✅ Is the entire key copied?
   - Must include ALL lines
   - No missing lines in the middle
   - No extra spaces before/after

3. ✅ Are line breaks correct?
   - Key should have multiple lines
   - Not all on one line
   - Not with extra line breaks

4. ✅ Is it the private key?
   - NOT the public key (`.pub` file)
   - NOT starting with `ssh-rsa` or `ssh-ed25519`

**Solutions:**
- Copy the entire key including header/footer
- Use "Upload SSH Key" button instead of paste
- Download fresh key from RunPod
- Test key format:
  ```bash
  python test_ssh_connection.py
  ```

---

### Issue 4: Backend not running

**Symptoms:**
- Cannot access http://localhost:8000
- "Connection refused" when testing
- Frontend shows "Network Error"

**Solution:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend should start on http://localhost:8000

---

### Issue 5: Frontend not running

**Symptoms:**
- Cannot access http://localhost:3000
- Dashboard not loading

**Solution:**
```bash
cd frontend
npm install
npm run dev
```

Frontend should start on http://localhost:3000

---

## 🔧 Step-by-Step Connection Process

### Step 1: Get RunPod Connection Details

1. Go to https://runpod.io
2. Navigate to your Pods
3. Click on your pod
4. Find these details:
   - **Pod Public IP**: e.g., `74.82.29.209`
   - **SSH Port**: Look for "SSH over exposed TCP", e.g., `14441`
   - **SSH Private Key**: Download from RunPod settings

### Step 2: Test Connection (Recommended)

Run the diagnostic script:
```bash
python test_ssh_connection.py
```

Enter your connection details when prompted.

If all tests pass, proceed to Step 3.

If tests fail, follow the error messages to fix issues.

### Step 3: Connect via Dashboard

1. Start backend:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. Start frontend:
   ```bash
   cd frontend
   npm run dev
   ```

3. Open http://localhost:3000

4. Sign in to dashboard

5. Fill in connection details:
   - Pod Public IP Address
   - SSH Port
   - SSH Username (root)
   - SSH Private Key (paste or upload)

6. Click "🧪 Test Connection"
   - Wait for validation
   - Check results

7. Click "🔌 Connect"
   - Status should change to 🟢 Connected

### Step 4: Verify Connection

Once connected, try:
- Click "🎮 Check GPU" - Should show nvidia-smi output
- Click "📓 Open Jupyter Lab" - Should open in new tab
- Click "💻 Open Web Terminal" - Should open in new tab

---

## 🐛 Advanced Debugging

### Check Backend Logs

```bash
cd backend
uvicorn app.main:app --reload
```

Look for error messages like:
```
ERROR:app.connection:SSH connection failed: ...
ERROR:app.connection:Failed to import private key: ...
```

### Test SSH Manually

```bash
ssh -i /path/to/private_key root@<pod-ip> -p <ssh-port>
```

If this works, the issue is with the application, not SSH.

If this fails, the issue is with SSH configuration.

### Check AsyncSSH Version

```bash
cd backend
pip show asyncssh
```

Should be version 2.14.2 or higher.

If not:
```bash
pip install --upgrade asyncssh
```

### Test Key Import

```python
import asyncssh

with open('your_key.pem', 'r') as f:
    key_content = f.read()

try:
    key = asyncssh.import_private_key(key_content)
    print(f"Success! Key type: {type(key).__name__}")
except Exception as e:
    print(f"Failed: {e}")
```

---

## 📚 Additional Resources

- **RunPod Connection Guide**: `docs/RUNPOD_CONNECTION_GUIDE.md`
- **SSH Key Troubleshooting**: `docs/SSH_KEY_TROUBLESHOOTING.md`
- **Quick Reference**: `docs/QUICK_REFERENCE.md`
- **RunPod Documentation**: https://docs.runpod.io

---

## 💡 Pro Tips

### Tip 1: Use the Test Script First
Always run `python test_ssh_connection.py` before trying the dashboard. It provides detailed diagnostics.

### Tip 2: Check Pod Status
Ensure your pod is running (green status) in RunPod dashboard before connecting.

### Tip 3: Copy Entire Key
When copying private key, select ALL text including header and footer lines.

### Tip 4: Use Upload Button
If copy/paste isn't working, use the "Upload SSH Key" button in the dashboard.

### Tip 5: Check Backend Logs
Backend logs show exactly what's wrong. Keep the terminal visible when testing.

### Tip 6: Test Network First
Use `telnet` or `nc` to verify you can reach the pod before testing SSH.

### Tip 7: Fresh Key
If nothing works, generate a new SSH key pair and add it to RunPod:
```bash
ssh-keygen -t ed25519 -f runpod_key -N ""
# Add runpod_key.pub to RunPod
# Use runpod_key (private) in dashboard
```

---

## ❓ Still Having Issues?

If you've tried everything and still can't connect:

1. **Run the diagnostic script**:
   ```bash
   python test_ssh_connection.py
   ```

2. **Check backend logs** for specific errors

3. **Verify pod is running** in RunPod dashboard

4. **Test manual SSH connection**:
   ```bash
   ssh -i your_key root@pod-ip -p ssh-port
   ```

5. **Try a different network** (sometimes corporate firewalls block SSH)

6. **Contact RunPod support** if pod-side issues

---

**Need more help?** Check the detailed guides in the `docs/` folder!
