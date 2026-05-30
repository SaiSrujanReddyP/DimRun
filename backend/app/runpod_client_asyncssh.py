import asyncssh
import asyncio
import logging
from typing import Optional, Callable, AsyncIterator
from pathlib import Path
from .config import settings

logger = logging.getLogger(__name__)


class RunPodClient:
    """Client for interacting with RunPod instances via SSH using asyncssh"""
    
    def __init__(self):
        self.ssh_connection: Optional[asyncssh.SSHClientConnection] = None
        self.sftp_client: Optional[asyncssh.SFTPClient] = None
        
    async def connect(self) -> bool:
        """Establish SSH connection to RunPod instance"""
        try:
            # Prepare connection options
            connect_kwargs = {
                'host': settings.runpod_ssh_host,
                'port': settings.runpod_ssh_port,
                'username': settings.runpod_ssh_user,
                'known_hosts': None,  # Disable host key checking (use with caution)
            }
            
            # Add SSH key if provided
            if settings.runpod_ssh_key_path:
                connect_kwargs['client_keys'] = [settings.runpod_ssh_key_path]
            
            # Connect
            self.ssh_connection = await asyncssh.connect(**connect_kwargs)
            
            # Open SFTP client
            self.sftp_client = await self.ssh_connection.start_sftp_client()
            
            logger.info("Successfully connected to RunPod instance")
            return True
            
        except asyncssh.Error as e:
            logger.error(f"SSH connection failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Failed to connect to RunPod: {e}")
            return False
    
    async def disconnect(self):
        """Close SSH connection"""
        try:
            if self.sftp_client:
                self.sftp_client.exit()
            if self.ssh_connection:
                self.ssh_connection.close()
                await self.ssh_connection.wait_closed()
            logger.info("Disconnected from RunPod instance")
        except Exception as e:
            logger.error(f"Error during disconnect: {e}")
    
    async def upload_file(self, local_path: str, remote_path: str, progress_callback: Optional[Callable] = None):
        """Upload file to RunPod instance"""
        if not self.sftp_client:
            raise ConnectionError("Not connected to RunPod")
        
        try:
            # Ensure remote directory exists
            remote_dir = str(Path(remote_path).parent)
            await self.execute_command(f"mkdir -p {remote_dir}")
            
            # Upload file
            await self.sftp_client.put(local_path, remote_path)
            
            logger.info(f"Uploaded {local_path} to {remote_path}")
            
        except asyncssh.Error as e:
            logger.error(f"SFTP upload failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to upload file: {e}")
            raise
    
    async def download_file(self, remote_path: str, local_path: str):
        """Download file from RunPod instance"""
        if not self.sftp_client:
            raise ConnectionError("Not connected to RunPod")
        
        try:
            # Ensure local directory exists
            Path(local_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Download file
            await self.sftp_client.get(remote_path, local_path)
            
            logger.info(f"Downloaded {remote_path} to {local_path}")
            
        except asyncssh.Error as e:
            logger.error(f"SFTP download failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to download file: {e}")
            raise
    
    async def execute_command(self, command: str) -> tuple[str, str, int]:
        """Execute command on RunPod instance and return stdout, stderr, exit_code"""
        if not self.ssh_connection:
            raise ConnectionError("Not connected to RunPod")
        
        try:
            result = await self.ssh_connection.run(command, check=False)
            
            stdout_text = result.stdout if result.stdout else ""
            stderr_text = result.stderr if result.stderr else ""
            exit_code = result.exit_status if result.exit_status is not None else 0
            
            return stdout_text, stderr_text, exit_code
            
        except asyncssh.Error as e:
            logger.error(f"Command execution failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to execute command: {e}")
            raise
    
    async def execute_command_stream(self, command: str) -> AsyncIterator[str]:
        """Execute command and stream output line by line"""
        if not self.ssh_connection:
            raise ConnectionError("Not connected to RunPod")
        
        try:
            # Create SSH process
            async with self.ssh_connection.create_process(command) as process:
                # Stream stdout
                async for line in process.stdout:
                    if line:
                        yield line.strip()
                
                # Wait for process to complete
                await process.wait()
                
                # Stream any stderr
                if process.stderr:
                    async for line in process.stderr:
                        if line:
                            yield f"[ERROR] {line.strip()}"
                
        except asyncssh.Error as e:
            logger.error(f"Command streaming failed: {e}")
            yield f"[ERROR] SSH Error: {str(e)}"
            raise
        except Exception as e:
            logger.error(f"Failed to stream command output: {e}")
            yield f"[ERROR] {str(e)}"
            raise
    
    async def check_gpu(self) -> dict:
        """Check GPU availability and status"""
        try:
            stdout, stderr, exit_code = await self.execute_command(
                "nvidia-smi --query-gpu=name,memory.total,memory.used,utilization.gpu --format=csv,noheader"
            )
            
            if exit_code == 0 and stdout:
                parts = stdout.strip().split(',')
                return {
                    "available": True,
                    "name": parts[0].strip(),
                    "memory_total": parts[1].strip(),
                    "memory_used": parts[2].strip(),
                    "utilization": parts[3].strip()
                }
            else:
                return {"available": False, "error": stderr}
                
        except Exception as e:
            logger.error(f"Failed to check GPU: {e}")
            return {"available": False, "error": str(e)}
    
    async def prepare_workspace(self, run_id: str):
        """Prepare workspace directories for a new run"""
        commands = [
            f"mkdir -p {settings.runpod_images_dir}",
            f"mkdir -p {settings.runpod_yaml_dir}",
            f"mkdir -p {settings.runpod_runs_dir}/{run_id}"
        ]
        
        for cmd in commands:
            await self.execute_command(cmd)
    
    async def unzip_images(self, zip_path: str, extract_to: str):
        """Unzip uploaded images"""
        command = f"unzip -o {zip_path} -d {extract_to}"
        stdout, stderr, exit_code = await self.execute_command(command)
        
        if exit_code != 0:
            raise RuntimeError(f"Failed to unzip images: {stderr}")
        
        # Clean up zip file
        await self.execute_command(f"rm {zip_path}")
    
    async def cleanup_debug_folders(self, run_dir: str):
        """Remove debug folders from results"""
        command = f"find {run_dir} -type d -name 'debug' -exec rm -rf {{}} +"
        await self.execute_command(command)
    
    async def compress_results(self, run_dir: str, output_path: str):
        """Compress results directory"""
        command = f"cd {Path(run_dir).parent} && tar -czf {output_path} {Path(run_dir).name}"
        stdout, stderr, exit_code = await self.execute_command(command)
        
        if exit_code != 0:
            raise RuntimeError(f"Failed to compress results: {stderr}")


# Global client instance
runpod_client = RunPodClient()
