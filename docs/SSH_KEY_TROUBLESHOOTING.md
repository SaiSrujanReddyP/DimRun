# SSH Key Troubleshooting Guide

## 🔍 Debugging "Invalid private key format" Error

If you're getting an "Invalid private key format" error, follow these steps to diagnose and fix the issue.

## ✅ Step 1: Test Your Key Format

1. **Restart backend** (to load latest code):
   ```bash
   cd backend
   # Stop server (Ctrl+C)
   uvicorn app.main:app --reload
   ```

2. **Go to dashboard**: http://localhost:3000/dashboard

3. **Paste your private key** in the SSH Private Key field

4. **Click "🔑 Test Key Format"** button (new button added)

5. **Check the result**:
   - ✅ If successful: Shows key type (RSAKey, Ed25519Key, etc.)
   - ❌ If failed: Shows detailed error message

## 🔑 Common Key Format Issues

### Issue 1: Incomplete Key
**Problem**: Key is missing header or footer lines

**Example of WRONG format:**
```
MIIEpAIBAAKCAQEA...
(missing header and footer)
```

**Example of CORRECT format:**
```
-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
...
-----END RSA PRIVATE KEY-----
```

**Solution**: Copy the ENTIRE key including:
- Header line (`-----BEGIN...-----`)
- All content lines
- Footer line (`-----END...-----`)

### Issue 2: Extra Spaces or Characters
**Problem**: Extra spaces, tabs, or characters before/after key

**Example of WRONG format:**
```
   -----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
-----END RSA PRIVATE KEY-----   
```

**Solution**: Remove all leading/trailing spaces

### Issue 3: Line Break Issues
**Problem**: Key pasted as single line or with wrong line breaks

**Example of WRONG format:**
```
-----BEGIN RSA PRIVATE KEY-----MIIEpAIBAAKCAQEA...-----END RSA PRIVATE KEY-----
```

**Solution**: Ensure key has proper line breaks (64 characters per line for content)

### Issue 4: Wrong Key Type
**Problem**: Trying to use public key instead of private key

**Public key (WRONG)**:
```
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQC...
```

**Private key (CORRECT)**:
```
-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
-----END RSA PRIVATE KEY-----
```

**Solution**: Use the private key file (usually `id_rsa` or `id_ed25519`), not the `.pub` file

## 📝 Supported Key Formats

### Ed25519 (OpenSSH Format)
```
-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAAAMwAAAAtzc2gtZW
QyNTUxOQAAACBqxxx...
-----END OPENSSH PRIVATE KEY-----
```

### RSA (PEM Format)
```
-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
-----END RSA PRIVATE KEY-----
```

### RSA (OpenSSH Format)
```
-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABFwAAAAdzc2gtcn
NhAAAAAwEAAQAAAQEA...
-----END OPENSSH PRIVATE KEY-----
```

### ECDSA
```
-----BEGIN EC PRIVATE KEY-----
MHcCAQEEIIGN...
-----END EC PRIVATE KEY-----
```

## 🧪 Testing Process

### Test 1: Key Format Test
```
Click "🔑 Test Key Format" button
↓
Backend tries to import key
↓
Shows result:
- ✅ Success: "Key imported successfully! Key type: Ed25519Key"
- ❌ Failure: "Key import failed: Invalid key format"
```

### Test 2: Connection Test
```
Click "🧪 Test Connection" button
↓
Backend imports key + connects to server
↓
Shows result:
- ✅ Success: "SSH connection successful"
- ❌ Failure: Specific error message
```

### Test 3: Full Connection
```
Click "🔌 Connect" button
↓
Backend connects and maintains connection
↓
Status changes to 🟢 Connected
```

## 🔧 How to Get Your Private Key

### From RunPod

1. **Go to RunPod dashboard**
2. **Find your pod**
3. **Look for "SSH" section**
4. **Download private key** or copy from settings

### From Local Machine

**Linux/Mac:**
```bash
# Ed25519 key
cat ~/.ssh/id_ed25519

# RSA key
cat ~/.ssh/id_rsa
```

**Windows:**
```powershell
# Ed25519 key
type %USERPROFILE%\.ssh\id_ed25519

# RSA key
type %USERPROFILE%\.ssh\id_rsa
```

### Generate New Key

**Ed25519 (Recommended):**
```bash
ssh-keygen -t ed25519 -f my_key -N ""
cat my_key
```

**RSA:**
```bash
ssh-keygen -t rsa -b 4096 -f my_key -N ""
cat my_key
```

## 🐛 Backend Logs

Check backend logs for detailed error messages:

```bash
cd backend
uvicorn app.main:app --reload
```

Look for lines like:
```
INFO:app.connection:Testing with key format: -----BEGIN OPENSSH PRIVATE KEY-----
ERROR:app.connection:Failed to import private key (ValueError): Invalid key format
```

## 📊 Error Messages Explained

### "Invalid key format"
**Cause**: Key string cannot be parsed by AsyncSSH

**Solutions**:
1. Check key has header and footer
2. Ensure no extra spaces
3. Verify line breaks are correct
4. Make sure it's a private key, not public key

### "Key is encrypted but no passphrase provided"
**Cause**: Private key is encrypted with a passphrase

**Solution**: Remove passphrase from key:
```bash
ssh-keygen -p -f my_key -N ""
```

### "Connection rejected by server"
**Cause**: Server refused the connection

**Solutions**:
1. Check pod is running
2. Verify IP address is correct
3. Verify SSH port is correct

### "Authentication failed"
**Cause**: Private key doesn't match public key on server

**Solutions**:
1. Verify you're using the correct private key
2. Check public key is in server's `~/.ssh/authorized_keys`
3. Ensure key permissions are correct on server

## 🎯 Quick Checklist

Before clicking "Test Connection", verify:

- [ ] Private key includes `-----BEGIN` line
- [ ] Private key includes `-----END` line
- [ ] No extra spaces before/after key
- [ ] Key has proper line breaks
- [ ] Using private key (not public key)
- [ ] Pod IP address is correct
- [ ] SSH port is correct
- [ ] Pod is running

## 💡 Pro Tips

### Tip 1: Use "Test Key Format" First
Always click "🔑 Test Key Format" before "🧪 Test Connection". This isolates key format issues from connection issues.

### Tip 2: Check Backend Logs
Backend logs show exactly what's wrong with the key format.

### Tip 3: Copy from Terminal
When copying key from terminal, select ALL lines including header and footer.

### Tip 4: Use Text Editor
If copy/paste isn't working, save key to a file and upload using "Upload SSH Key" button.

### Tip 5: Test with Simple Key
Generate a new unencrypted key for testing:
```bash
ssh-keygen -t ed25519 -f test_key -N ""
cat test_key
```

## 🔄 Still Not Working?

If you've tried everything and it still doesn't work:

1. **Check AsyncSSH version**:
   ```bash
   cd backend
   pip show asyncssh
   ```
   Should be version 2.14.2 or higher

2. **Reinstall dependencies**:
   ```bash
   cd backend
   pip install --upgrade asyncssh
   ```

3. **Check backend logs** for detailed error messages

4. **Try with a freshly generated key**:
   ```bash
   ssh-keygen -t ed25519 -f new_test_key -N ""
   cat new_test_key
   ```

5. **Verify RunPod pod is accessible**:
   ```bash
   ssh -i your_key root@pod_ip -p ssh_port
   ```

## 📚 Additional Resources

- **AsyncSSH Docs**: https://asyncssh.readthedocs.io
- **SSH Key Formats**: https://www.ssh.com/academy/ssh/key
- **RunPod SSH Guide**: https://docs.runpod.io

---

**Status**: Troubleshooting guide complete

**New Feature**: "🔑 Test Key Format" button added to help debug key issues

**Next Step**: Click "Test Key Format" to see exactly what's wrong with your key!
