# SSH Connection Troubleshooting

## Quick Start

Run the automated test:

**Windows:**
```bash
quick_start.bat
```

**Linux/Mac:**
```bash
chmod +x quick_start.sh
./quick_start.sh
```

Or manually:
```bash
python test_ssh_connection.py
```

## Common Issues

### 1. Connection Timeout
- Check pod is running in RunPod
- Verify IP address and port
- Wait 1-2 minutes if pod just started

### 2. Authentication Failed
- Use private key (not .pub file)
- Verify key format (starts with -----BEGIN)
- Check username is 'root'
- Remove key passphrase if encrypted

### 3. Invalid Key Format
- Copy entire key including header/footer
- No extra spaces
- Use "Upload SSH Key" button

### 4. Backend Not Running
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Test Manually

```bash
ssh -i /path/to/key root@<pod-ip> -p <port>
```

## More Help

See `SSH_CONNECTION_HELP.md` for detailed guide.
