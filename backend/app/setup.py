import logging
from typing import AsyncIterator
from .connection import connection_manager
from .config import settings

logger = logging.getLogger(__name__)


class EnvironmentSetup:
    """Handles RunPod environment setup for Deep Image Matching"""
    
    SETUP_SCRIPT = """#!/bin/bash
set -e

echo "===== STARTING SETUP ====="

# Update system
echo "Updating system packages..."
apt update && apt install -y git unzip screen python3-pip

# Move to workspace
cd /workspace

# Clone repository if not exists
if [ ! -d "deep-image-matching" ]; then
    echo "Cloning Deep Image Matching repository..."
    git clone https://github.com/3DOM-FBK/deep-image-matching.git
else
    echo "Deep Image Matching repository already exists"
fi

# Install Python dependencies
echo "Installing Deep Image Matching..."
cd deep-image-matching
pip install -e .
pip install pycolmap

# Create standard folders
echo "Creating workspace directories..."
mkdir -p /workspace/images
mkdir -p /workspace/yaml
mkdir -p /workspace/runs

# GPU check
echo "===== GPU CHECK ====="
nvidia-smi

echo "===== SETUP COMPLETE ====="
"""

    REINSTALL_SCRIPT = """#!/bin/bash
set -e

echo "===== STARTING REINSTALL ====="

# Remove existing installation
echo "Removing existing Deep Image Matching installation..."
cd /workspace
rm -rf deep-image-matching

# Clone repository
echo "Cloning Deep Image Matching repository..."
git clone https://github.com/3DOM-FBK/deep-image-matching.git

# Install Python dependencies
echo "Installing Deep Image Matching..."
cd deep-image-matching
pip install -e .
pip install pycolmap

# Create standard folders
echo "Creating workspace directories..."
mkdir -p /workspace/images
mkdir -p /workspace/yaml
mkdir -p /workspace/runs

# GPU check
echo "===== GPU CHECK ====="
nvidia-smi

echo "===== REINSTALL COMPLETE ====="
"""
    
    @staticmethod
    async def check_environment() -> dict:
        """Check if environment is already set up"""
        try:
            if not connection_manager.is_connected:
                raise RuntimeError("Not connected to RunPod. Please connect first.")
            
            # Check if DIM directory exists
            result = await connection_manager.execute_command(
                "ls -la /workspace/deep-image-matching 2>&1"
            )
            dim_installed = result.get("success", False) and result.get("exit_status") == 0
            
            # Double check with test command
            if dim_installed:
                result2 = await connection_manager.execute_command(
                    "test -d /workspace/deep-image-matching && echo 'YES' || echo 'NO'"
                )
                dim_installed = "YES" in result2.get("stdout", "")
            
            # Check if workspace directories exist
            result = await connection_manager.execute_command(
                "ls -la /workspace/images /workspace/yaml /workspace/runs 2>&1"
            )
            workspace_ready = result.get("success", False) and result.get("exit_status") == 0
            
            # Check GPU
            gpu_output = await connection_manager.check_gpu()
            gpu_available = "NVIDIA" in gpu_output
            
            # Get detailed status for debugging
            ls_result = await connection_manager.execute_command("ls -la /workspace/")
            workspace_contents = ls_result.get("stdout", "")
            
            return {
                "dim_installed": dim_installed,
                "workspace_ready": workspace_ready,
                "gpu_available": gpu_available,
                "gpu_info": {"output": gpu_output} if gpu_available else {},
                "workspace_contents": workspace_contents  # For debugging
            }
            
        except Exception as e:
            logger.error(f"Failed to check environment: {e}")
            return {
                "dim_installed": False,
                "workspace_ready": False,
                "gpu_available": False,
                "error": str(e)
            }
    
    @staticmethod
    async def setup_environment(reinstall: bool = False) -> AsyncIterator[str]:
        """Set up the RunPod environment with real-time log streaming"""
        try:
            yield "Connecting to setup service..."
            
            # Ensure connection
            if not connection_manager.is_connected:
                yield "❌ Not connected to RunPod. Please connect first."
                return
            
            yield "Connected to setup service..."
            yield "Starting environment setup..."
            yield "---"
            
            # Always show current workspace status
            yield "Checking current workspace status..."
            ls_result = await connection_manager.execute_command("ls -la /workspace/")
            workspace_listing = ls_result.get("stdout", "")
            
            yield "Current /workspace contents:"
            for line in workspace_listing.split('\n')[:10]:  # Show first 10 lines
                if line.strip():
                    yield f"  {line}"
            yield "---"
            
            # Check current status if not reinstalling
            if not reinstall:
                yield "Checking environment status..."
                env_status = await EnvironmentSetup.check_environment()
                
                yield f"Deep Image Matching: {'✅ Found' if env_status.get('dim_installed') else '❌ Not Found'}"
                yield f"Workspace directories: {'✅ Found' if env_status.get('workspace_ready') else '❌ Not Found'}"
                yield f"GPU: {'✅ Available' if env_status.get('gpu_available') else '❌ Not Available'}"
                yield "---"
                
                if env_status.get("dim_installed") and env_status.get("workspace_ready"):
                    yield "✅ Environment is already set up!"
                    yield "Skipping setup. Click 'Reinstall' if you want to reinstall."
                    return
                
                yield "Environment needs setup. Proceeding with installation..."
                yield "---"
            else:
                yield "🔄 Reinstalling environment (this will remove existing installation)..."
                yield "---"
            
            # Create temporary script file
            script_content = EnvironmentSetup.REINSTALL_SCRIPT if reinstall else EnvironmentSetup.SETUP_SCRIPT
            script_path = "/tmp/setup_dim.sh"
            
            yield "Creating setup script..."
            
            # Upload script
            await connection_manager.write_file(script_path, script_content)
            await connection_manager.execute_command(f"chmod +x {script_path}")
            
            yield "Executing setup script..."
            yield "This may take several minutes..."
            yield "---"
            
            # Execute script and stream output
            command = f"bash {script_path}"
            
            async for output in connection_manager.execute_command_stream(command):
                if output["type"] == "stdout":
                    yield output["line"]
                elif output["type"] == "stderr":
                    yield f"[ERROR] {output['line']}"
                elif output["type"] == "exit":
                    if output["code"] != 0:
                        yield f"⚠️ Setup script exited with code {output['code']}"
            
            yield "---"
            yield "Verifying installation..."
            
            # Verify installation
            env_status = await EnvironmentSetup.check_environment()
            
            # Show detailed verification
            yield "Verification Results:"
            if env_status.get("dim_installed"):
                yield "  ✅ Deep Image Matching directory found"
            else:
                yield "  ❌ Deep Image Matching directory NOT found"
            
            if env_status.get("workspace_ready"):
                yield "  ✅ Workspace directories created"
            else:
                yield "  ❌ Workspace directories NOT found"
            
            if env_status.get("gpu_available"):
                yield "  ✅ GPU Available"
            else:
                yield "  ⚠️ GPU not detected"
            
            # Show final workspace listing
            yield "---"
            yield "Final /workspace contents:"
            ls_result = await connection_manager.execute_command("ls -la /workspace/")
            workspace_listing = ls_result.get("stdout", "")
            for line in workspace_listing.split('\n')[:10]:
                if line.strip():
                    yield f"  {line}"
            
            # Cleanup
            await connection_manager.execute_command(f"rm -f {script_path}")
            
            yield "---"
            if env_status.get("dim_installed") and env_status.get("workspace_ready"):
                yield "🎉 Environment setup completed successfully!"
            else:
                yield "⚠️ Setup completed but verification failed."
                yield "Please check the logs above for errors."
                yield "You may need to manually install or check pod permissions."
            
        except Exception as e:
            logger.error(f"Environment setup failed: {e}")
            yield f"❌ Error: {str(e)}"
            raise
    
    @staticmethod
    async def quick_check() -> dict:
        """Quick check of environment status"""
        try:
            env_status = await EnvironmentSetup.check_environment()
            
            if env_status.get("dim_installed") and env_status.get("workspace_ready"):
                return {
                    "status": "ready",
                    "message": "Environment is ready",
                    "details": env_status
                }
            elif env_status.get("dim_installed"):
                return {
                    "status": "partial",
                    "message": "DIM installed but workspace incomplete",
                    "details": env_status
                }
            else:
                return {
                    "status": "not_ready",
                    "message": "Environment needs setup",
                    "details": env_status
                }
                
        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "details": {}
            }



# Global setup status cache
_setup_status_cache = {
    "last_check": None,
    "status": None
}
