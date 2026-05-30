#!/usr/bin/env python3
"""
Quick script to check what's actually in your RunPod workspace
"""

import asyncio
import sys

# Add backend to path
sys.path.insert(0, 'backend')

from app.connection import connection_manager, ConnectionDetails


async def check_workspace():
    """Check workspace contents"""
    
    print("=" * 70)
    print("WORKSPACE CHECKER")
    print("=" * 70)
    print()
    
    # Get connection details
    print("Enter your RunPod connection details:")
    host = input("SSH Host: ").strip()
    port = int(input("SSH Port: ").strip() or "22")
    username = input("SSH Username (default root): ").strip() or "root"
    
    print("\nPaste your private key (press Ctrl+D when done):")
    print("(or Ctrl+Z then Enter on Windows)")
    private_key_lines = []
    try:
        while True:
            line = input()
            private_key_lines.append(line)
    except EOFError:
        pass
    
    private_key = '\n'.join(private_key_lines)
    
    if not private_key.strip():
        print("\n❌ No private key provided")
        return
    
    print("\n" + "=" * 70)
    print("CONNECTING...")
    print("=" * 70)
    
    # Create connection details
    details = ConnectionDetails(
        host=host,
        port=port,
        username=username,
        privateKey=private_key
    )
    
    # Connect
    result = await connection_manager.connect(details)
    
    if not result.get("success"):
        print(f"\n❌ Connection failed: {result.get('message')}")
        return
    
    print(f"✅ {result.get('message')}")
    print()
    
    # Check workspace
    print("=" * 70)
    print("WORKSPACE CONTENTS")
    print("=" * 70)
    
    result = await connection_manager.execute_command("ls -la /workspace/")
    print(result.get("stdout", ""))
    
    print()
    print("=" * 70)
    print("CHECKING DEEP IMAGE MATCHING")
    print("=" * 70)
    
    result = await connection_manager.execute_command(
        "test -d /workspace/deep-image-matching && echo 'EXISTS' || echo 'NOT_EXISTS'"
    )
    status = result.get("stdout", "").strip()
    print(f"Deep Image Matching directory: {status}")
    
    if status == "EXISTS":
        print("\nContents of /workspace/deep-image-matching:")
        result = await connection_manager.execute_command("ls -la /workspace/deep-image-matching/")
        print(result.get("stdout", ""))
    
    print()
    print("=" * 70)
    print("CHECKING WORKSPACE DIRECTORIES")
    print("=" * 70)
    
    for dir_name in ["images", "yaml", "runs"]:
        result = await connection_manager.execute_command(
            f"test -d /workspace/{dir_name} && echo 'EXISTS' || echo 'NOT_EXISTS'"
        )
        status = result.get("stdout", "").strip()
        print(f"/workspace/{dir_name}: {status}")
    
    print()
    print("=" * 70)
    print("DISK USAGE")
    print("=" * 70)
    
    result = await connection_manager.execute_command("df -h /workspace/")
    print(result.get("stdout", ""))
    
    print()
    print("=" * 70)
    print("PYTHON PACKAGES")
    print("=" * 70)
    
    result = await connection_manager.execute_command("pip list | grep -i 'deep\\|image\\|matching' || echo 'No matching packages found'")
    print(result.get("stdout", ""))
    
    # Disconnect
    await connection_manager.disconnect()
    print()
    print("✅ Check complete!")


if __name__ == "__main__":
    try:
        asyncio.run(check_workspace())
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
