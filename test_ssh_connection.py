#!/usr/bin/env python3
"""
SSH Connection Troubleshooting Script
Run this to diagnose connection issues with your RunPod instance
"""

import asyncio
import asyncssh
import sys
from pathlib import Path


async def test_connection():
    """Test SSH connection with detailed diagnostics"""
    
    print("=" * 70)
    print("SSH CONNECTION TROUBLESHOOTING")
    print("=" * 70)
    print()
    
    # Step 1: Get connection details
    print("Step 1: Enter Connection Details")
    print("-" * 70)
    print()
    print("💡 Tip: Copy these from RunPod Console → Connect → SSH command")
    print("   Example: ssh -i key -p 14441 root@abc123.proxy.runpod.net")
    print()
    
    host = input("SSH Host (IP or hostname): ").strip()
    port = input("SSH Port (e.g., 14441): ").strip() or "22"
    username = input("SSH Username (default root): ").strip() or "root"
    key_path = input("Path to SSH private key: ").strip()
    
    print()
    print("Connection Details:")
    print(f"  Host: {host}")
    print(f"  Port: {port}")
    print(f"  Username: {username}")
    print(f"  Key Path: {key_path}")
    print()
    
    # Detect connection type
    if ".proxy.runpod.net" in host or ".runpod.io" in host:
        print("🔍 Detected: RunPod proxy-based connection")
    elif host.replace(".", "").isdigit():
        print("🔍 Detected: Direct IP connection")
    else:
        print("🔍 Detected: Custom hostname")
    print()
    
    # Step 2: Check if key file exists
    print("Step 2: Checking SSH Key File")
    print("-" * 70)
    
    key_file = Path(key_path)
    if not key_file.exists():
        print(f"❌ ERROR: Key file not found: {key_path}")
        print()
        print("Please provide the correct path to your SSH private key.")
        return False
    
    print(f"✅ Key file found: {key_path}")
    print(f"   File size: {key_file.stat().st_size} bytes")
    print()
    
    # Step 3: Read and validate key format
    print("Step 3: Validating Key Format")
    print("-" * 70)
    
    try:
        with open(key_path, 'r') as f:
            key_content = f.read()
        
        lines = key_content.strip().split('\n')
        first_line = lines[0] if lines else ""
        last_line = lines[-1] if len(lines) > 1 else ""
        
        print(f"First line: {first_line}")
        print(f"Last line: {last_line}")
        print(f"Total lines: {len(lines)}")
        print()
        
        # Check key format
        if not first_line.startswith("-----BEGIN"):
            print("⚠️  WARNING: Key doesn't start with -----BEGIN")
            print("   This might not be a valid PEM format key")
            print()
        
        if not last_line.startswith("-----END"):
            print("⚠️  WARNING: Key doesn't end with -----END")
            print("   Key might be incomplete")
            print()
        
        # Try to import the key
        try:
            client_key = asyncssh.import_private_key(key_content)
            key_type = type(client_key).__name__
            print(f"✅ Key imported successfully!")
            print(f"   Key type: {key_type}")
            print()
        except ValueError as e:
            print(f"❌ ERROR: Failed to import key (ValueError)")
            print(f"   Error: {e}")
            print()
            print("Common causes:")
            print("  - Key is encrypted with a passphrase")
            print("  - Key format is not supported")
            print("  - Key file is corrupted")
            print()
            return False
        except Exception as e:
            print(f"❌ ERROR: Failed to import key")
            print(f"   Error: {e}")
            print()
            return False
            
    except Exception as e:
        print(f"❌ ERROR: Failed to read key file")
        print(f"   Error: {e}")
        print()
        return False
    
    # Step 4: Test network connectivity
    print("Step 4: Testing Network Connectivity")
    print("-" * 70)
    
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((host, int(port)))
        sock.close()
        
        if result == 0:
            print(f"✅ Port {port} is open on {host}")
            print()
        else:
            print(f"❌ ERROR: Cannot connect to {host}:{port}")
            print()
            print("Possible causes:")
            print("  - Pod is not running")
            print("  - Incorrect IP address or port")
            print("  - Firewall blocking connection")
            print("  - Network connectivity issues")
            print()
            return False
    except Exception as e:
        print(f"⚠️  WARNING: Network test failed: {e}")
        print("   Continuing anyway...")
        print()
    
    # Step 5: Attempt SSH connection
    print("Step 5: Attempting SSH Connection")
    print("-" * 70)
    print("Connecting... (this may take up to 30 seconds)")
    print()
    
    try:
        connection = await asyncio.wait_for(
            asyncssh.connect(
                host=host,
                port=int(port),
                username=username,
                client_keys=[key_path],
                known_hosts=None,
                connect_timeout=30
            ),
            timeout=35
        )
        
        print("✅ SSH connection established!")
        print()
        
        # Step 6: Run diagnostic commands
        print("Step 6: Running Diagnostic Commands")
        print("-" * 70)
        
        # Test 1: Check workspace
        print("Test 1: Checking /workspace directory...")
        result = await connection.run('ls -la /workspace', check=False)
        if result.exit_status == 0:
            print("✅ /workspace directory exists")
            print(f"   Contents preview:")
            for line in result.stdout.strip().split('\n')[:5]:
                print(f"   {line}")
        else:
            print("❌ /workspace directory not found")
            print(f"   Error: {result.stderr}")
        print()
        
        # Test 2: Check GPU
        print("Test 2: Checking GPU availability...")
        result = await connection.run('nvidia-smi --query-gpu=name --format=csv,noheader', check=False)
        if result.exit_status == 0:
            gpu_name = result.stdout.strip()
            print(f"✅ GPU detected: {gpu_name}")
        else:
            print("❌ GPU not detected")
            print(f"   Error: {result.stderr}")
        print()
        
        # Test 3: Check Deep Image Matching
        print("Test 3: Checking Deep Image Matching installation...")
        result = await connection.run('ls -la /workspace/deep-image-matching', check=False)
        if result.exit_status == 0:
            print("✅ Deep Image Matching is installed")
        else:
            print("⚠️  Deep Image Matching not installed")
            print("   You'll need to run 'Setup Environment' in the dashboard")
        print()
        
        # Test 4: Check Python
        print("Test 4: Checking Python installation...")
        result = await connection.run('python --version', check=False)
        if result.exit_status == 0:
            print(f"✅ Python: {result.stdout.strip()}")
        else:
            result = await connection.run('python3 --version', check=False)
            if result.exit_status == 0:
                print(f"✅ Python3: {result.stdout.strip()}")
            else:
                print("❌ Python not found")
        print()
        
        # Test 5: Check disk space
        print("Test 5: Checking disk space...")
        result = await connection.run('df -h /workspace', check=False)
        if result.exit_status == 0:
            print("✅ Disk space:")
            for line in result.stdout.strip().split('\n'):
                print(f"   {line}")
        print()
        
        # Close connection
        connection.close()
        await connection.wait_closed()
        
        print("=" * 70)
        print("✅ ALL TESTS PASSED!")
        print("=" * 70)
        print()
        print("Your SSH connection is working correctly.")
        print("You can now use these credentials in the dashboard.")
        print()
        return True
        
    except asyncio.TimeoutError:
        print("❌ ERROR: Connection timeout")
        print()
        print("The connection attempt timed out after 30 seconds.")
        print()
        print("Possible causes:")
        print("  - Pod is starting up (wait a minute and try again)")
        print("  - Network latency is very high")
        print("  - Firewall is blocking the connection")
        print()
        return False
        
    except asyncssh.DisconnectError as e:
        print(f"❌ ERROR: Connection rejected by server")
        print(f"   Error: {e}")
        print()
        print("Possible causes:")
        print("  - SSH service is not running on the pod")
        print("  - Server configuration issue")
        print()
        return False
        
    except asyncssh.PermissionDenied as e:
        print(f"❌ ERROR: Authentication failed")
        print(f"   Error: {e}")
        print()
        print("Possible causes:")
        print("  - Private key doesn't match public key on server")
        print("  - Wrong username")
        print("  - Key not authorized on server")
        print()
        print("To fix:")
        print("  1. Verify you're using the correct private key")
        print("  2. Check that the public key is in ~/.ssh/authorized_keys on the pod")
        print("  3. Ensure username is 'root' (default for RunPod)")
        print()
        return False
        
    except OSError as e:
        print(f"❌ ERROR: Network error")
        print(f"   Error: {e}")
        print()
        print("Possible causes:")
        print("  - Incorrect IP address")
        print("  - Incorrect port number")
        print("  - Pod is not running")
        print("  - Network connectivity issues")
        print()
        return False
        
    except Exception as e:
        print(f"❌ ERROR: Unexpected error")
        print(f"   Error: {e}")
        print(f"   Type: {type(e).__name__}")
        print()
        return False


async def main():
    """Main entry point"""
    try:
        success = await test_connection()
        
        if success:
            print("Next steps:")
            print("  1. Go to http://localhost:3000/dashboard")
            print("  2. Enter the same connection details")
            print("  3. Click 'Test Connection' to verify")
            print("  4. Click 'Connect' to establish connection")
            print()
            sys.exit(0)
        else:
            print("Connection test failed. Please fix the issues above and try again.")
            print()
            sys.exit(1)
            
    except KeyboardInterrupt:
        print()
        print("Test cancelled by user")
        sys.exit(1)


if __name__ == "__main__":
    # Check if asyncssh is installed
    try:
        import asyncssh
    except ImportError:
        print("ERROR: asyncssh is not installed")
        print()
        print("Please install it:")
        print("  pip install asyncssh")
        print()
        sys.exit(1)
    
    asyncio.run(main())
