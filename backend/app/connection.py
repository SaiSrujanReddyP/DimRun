"""
RunPod Connection Management

Handles dynamic SSH connections to RunPod instances.
Stores connection details in session memory (not persisted).
"""

import asyncio
import logging
from typing import Optional, Dict, Any
from pydantic import BaseModel
import asyncssh

logger = logging.getLogger(__name__)


class ConnectionDetails(BaseModel):
    """SSH connection details"""
    host: str
    port: int = 22
    username: str = "root"
    privateKey: str  # camelCase to match frontend


class ConnectionManager:
    """
    Manages SSH connection to RunPod instance.
    Stores connection in memory only (not persisted).
    """
    
    def __init__(self):
        self._connection: Optional[asyncssh.SSHClientConnection] = None
        self._details: Optional[ConnectionDetails] = None
        self._connected: bool = False
    
    @property
    def is_connected(self) -> bool:
        """Check if currently connected"""
        return self._connected and self._connection is not None
    
    @property
    def details(self) -> Optional[ConnectionDetails]:
        """Get current connection details"""
        return self._details
    
    async def connect(self, details: ConnectionDetails) -> Dict[str, Any]:
        """
        Establish SSH connection to RunPod instance
        
        Args:
            details: Connection details (host, port, username, private key)
            
        Returns:
            Dictionary with success status and message
        """
        try:
            # Close existing connection if any
            if self._connection:
                await self.disconnect()
            
            logger.info(f"Attempting to connect to {details.username}@{details.host}:{details.port}")
            
            # Clean up the private key string
            private_key_str = details.privateKey.strip()
            
            # Log key format for debugging (first line only)
            first_line = private_key_str.split('\n')[0] if private_key_str else "empty"
            logger.info(f"Private key format: {first_line}")
            
            # Try to import private key from string (supports RSA, ed25519, ECDSA, etc.)
            try:
                # AsyncSSH can import keys directly from string
                client_key = asyncssh.import_private_key(private_key_str)
                logger.info(f"Successfully imported private key, type: {type(client_key).__name__}")
            except ValueError as e:
                logger.error(f"Failed to import private key (ValueError): {e}")
                return {
                    "success": False,
                    "message": f"Invalid private key format. Please ensure you've copied the entire key including the header and footer lines. Error: {str(e)}"
                }
            except Exception as e:
                logger.error(f"Failed to import private key: {e}")
                return {
                    "success": False,
                    "message": f"Could not parse private key: {str(e)}"
                }
            
            # Create SSH connection using the imported key
            try:
                self._connection = await asyncssh.connect(
                    host=details.host,
                    port=details.port,
                    username=details.username,
                    client_keys=[client_key],
                    known_hosts=None,  # Skip host key verification (for dynamic IPs)
                    connect_timeout=30
                )
                logger.info("SSH connection established")
            except asyncssh.DisconnectError as e:
                logger.error(f"SSH disconnect error: {e}")
                return {
                    "success": False,
                    "message": f"Connection rejected by server: {str(e)}"
                }
            except asyncssh.PermissionDenied as e:
                logger.error(f"SSH permission denied: {e}")
                return {
                    "success": False,
                    "message": f"Authentication failed. Please check your private key matches the public key on the server."
                }
            except Exception as e:
                logger.error(f"SSH connection error: {e}")
                return {
                    "success": False,
                    "message": f"Connection failed: {str(e)}"
                }
            
            # Test connection by running a simple command
            result = await self._connection.run('ls /workspace', check=False)
            
            if result.exit_status == 0:
                self._connected = True
                self._details = details
                logger.info(f"Successfully connected to {details.host}")
                
                return {
                    "success": True,
                    "message": f"Connected to {details.username}@{details.host}:{details.port}",
                    "workspace_exists": True
                }
            else:
                await self.disconnect()
                logger.warning(f"Connected but /workspace not found: {result.stderr}")
                return {
                    "success": False,
                    "message": "Connected but /workspace directory not found. Is this a RunPod instance?"
                }
                
        except asyncssh.Error as e:
            logger.error(f"SSH connection error: {e}")
            await self.disconnect()
            return {
                "success": False,
                "message": f"SSH connection failed: {str(e)}"
            }
        except Exception as e:
            logger.error(f"Unexpected connection error: {e}")
            await self.disconnect()
            return {
                "success": False,
                "message": f"Connection failed: {str(e)}"
            }
    
    async def test_connection(self, details: ConnectionDetails) -> Dict[str, Any]:
        """
        Test SSH connection without storing it
        
        Args:
            details: Connection details to test
            
        Returns:
            Dictionary with test results
        """
        connection = None
        
        try:
            logger.info(f"Testing connection to {details.username}@{details.host}:{details.port}")
            
            # Clean up the private key string
            private_key_str = details.privateKey.strip()
            
            # Log key format for debugging (first line only)
            first_line = private_key_str.split('\n')[0] if private_key_str else "empty"
            logger.info(f"Testing with key format: {first_line}")
            
            # Import private key from string (supports RSA, ed25519, ECDSA, etc.)
            try:
                client_key = asyncssh.import_private_key(private_key_str)
                logger.info(f"Successfully imported private key for testing, type: {type(client_key).__name__}")
            except ValueError as e:
                logger.error(f"Failed to import private key (ValueError): {e}")
                return {
                    "success": False,
                    "message": f"Invalid private key format.\n\nPlease ensure:\n1. You've copied the ENTIRE key including header/footer\n2. Key starts with '-----BEGIN' and ends with '-----END'\n3. No extra spaces or characters\n\nError: {str(e)}"
                }
            except Exception as e:
                logger.error(f"Failed to import private key: {e}")
                return {
                    "success": False,
                    "message": f"Could not parse private key: {str(e)}"
                }
            
            # Attempt connection
            try:
                connection = await asyncssh.connect(
                    host=details.host,
                    port=details.port,
                    username=details.username,
                    client_keys=[client_key],
                    known_hosts=None,
                    connect_timeout=30
                )
                logger.info("Test connection established successfully")
            except asyncssh.DisconnectError as e:
                logger.error(f"SSH disconnect error: {e}")
                return {
                    "success": False,
                    "message": f"Connection rejected by server: {str(e)}"
                }
            except asyncssh.PermissionDenied as e:
                logger.error(f"SSH permission denied: {e}")
                return {
                    "success": False,
                    "message": f"Authentication failed.\n\nPossible causes:\n1. Private key doesn't match public key on server\n2. Wrong username\n3. Key not authorized on server"
                }
            except OSError as e:
                logger.error(f"Network error: {e}")
                return {
                    "success": False,
                    "message": f"Network error: {str(e)}\n\nPlease check:\n1. Pod IP address is correct\n2. SSH port is correct\n3. Pod is running"
                }
            except Exception as e:
                logger.error(f"Connection error: {e}")
                return {
                    "success": False,
                    "message": f"Connection failed: {str(e)}"
                }
            
            # Run test commands
            workspace_result = await connection.run('ls /workspace', check=False)
            gpu_result = await connection.run('nvidia-smi --query-gpu=name --format=csv,noheader', check=False)
            dim_result = await connection.run('ls /workspace/deep-image-matching', check=False)
            
            workspace_ok = workspace_result.exit_status == 0
            gpu_ok = gpu_result.exit_status == 0
            dim_ok = dim_result.exit_status == 0
            
            message_parts = [
                "✅ SSH connection successful",
                f"{'✅' if workspace_ok else '❌'} /workspace directory {'found' if workspace_ok else 'not found'}",
                f"{'✅' if gpu_ok else '❌'} GPU {'detected: ' + gpu_result.stdout.strip() if gpu_ok else 'not detected'}",
                f"{'✅' if dim_ok else '⚠️'} Deep Image Matching {'installed' if dim_ok else 'not installed (run Setup Environment)'}"
            ]
            
            connection.close()
            await connection.wait_closed()
            
            return {
                "success": True,
                "message": "\n".join(message_parts),
                "details": {
                    "workspace": workspace_ok,
                    "gpu": gpu_ok,
                    "dim": dim_ok
                }
            }
            
        except Exception as e:
            logger.error(f"Unexpected test error: {e}")
            if connection:
                connection.close()
                await connection.wait_closed()
            return {
                "success": False,
                "message": f"Test failed: {str(e)}"
            }
    
    async def disconnect(self):
        """Close SSH connection and clear details"""
        if self._connection:
            try:
                self._connection.close()
                await self._connection.wait_closed()
            except Exception as e:
                logger.error(f"Error closing connection: {e}")
        
        self._connection = None
        self._details = None
        self._connected = False
        logger.info("Disconnected from RunPod")
    
    async def execute_command(self, command: str, timeout: int = 300) -> Dict[str, Any]:
        """
        Execute command on connected RunPod instance
        
        Args:
            command: Command to execute
            timeout: Command timeout in seconds
            
        Returns:
            Dictionary with command output and exit status
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to RunPod. Please connect first.")
        
        try:
            result = await asyncio.wait_for(
                self._connection.run(command, check=False),
                timeout=timeout
            )
            
            return {
                "success": result.exit_status == 0,
                "exit_status": result.exit_status,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except asyncio.TimeoutError:
            logger.error(f"Command timeout after {timeout}s: {command}")
            return {
                "success": False,
                "exit_status": -1,
                "stdout": "",
                "stderr": f"Command timeout after {timeout} seconds"
            }
        except Exception as e:
            logger.error(f"Command execution error: {e}")
            return {
                "success": False,
                "exit_status": -1,
                "stdout": "",
                "stderr": str(e)
            }
    
    async def check_gpu(self) -> str:
        """
        Check GPU status using nvidia-smi
        
        Returns:
            GPU information as string
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to RunPod. Please connect first.")
        
        try:
            result = await self._connection.run('nvidia-smi', check=False)
            
            if result.exit_status == 0:
                return result.stdout
            else:
                return f"Error checking GPU:\n{result.stderr}"
        except Exception as e:
            logger.error(f"GPU check error: {e}")
            return f"Error checking GPU: {str(e)}"
    
    async def upload_file(self, local_path: str, remote_path: str):
        """
        Upload file to RunPod instance via SFTP
        
        Args:
            local_path: Local file path
            remote_path: Remote destination path
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to RunPod. Please connect first.")
        
        try:
            async with self._connection.start_sftp_client() as sftp:
                await sftp.put(local_path, remote_path)
                logger.info(f"Uploaded {local_path} to {remote_path}")
        except Exception as e:
            logger.error(f"File upload error: {e}")
            raise
    
    async def download_file(self, remote_path: str, local_path: str):
        """
        Download file from RunPod instance via SFTP
        
        Args:
            remote_path: Remote file path
            local_path: Local destination path
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to RunPod. Please connect first.")
        
        try:
            async with self._connection.start_sftp_client() as sftp:
                await sftp.get(remote_path, local_path)
                logger.info(f"Downloaded {remote_path} to {local_path}")
        except Exception as e:
            logger.error(f"File download error: {e}")
            raise
    
    async def write_file(self, remote_path: str, content: str):
        """
        Write text content to remote file via SFTP
        
        Args:
            remote_path: Remote file path
            content: Text content to write
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to RunPod. Please connect first.")
        
        try:
            async with self._connection.start_sftp_client() as sftp:
                # Write content to remote file
                async with sftp.open(remote_path, 'w') as f:
                    await f.write(content)
                logger.info(f"Wrote {len(content)} bytes to {remote_path}")
        except Exception as e:
            logger.error(f"File write error: {e}")
            raise
    
    async def execute_command_stream(self, command: str):
        """
        Execute command and stream output line by line
        
        Args:
            command: Command to execute
            
        Yields:
            Lines of output as they arrive
        """
        if not self.is_connected:
            raise RuntimeError("Not connected to RunPod. Please connect first.")
        
        try:
            # Run command and capture output
            async with self._connection.create_process(command) as process:
                # Stream stdout
                async for line in process.stdout:
                    yield {"type": "stdout", "line": line.strip()}
                
                # Wait for process to complete
                await process.wait()
                
                # Get stderr if any
                stderr = await process.stderr.read()
                if stderr:
                    for line in stderr.strip().split('\n'):
                        if line:
                            yield {"type": "stderr", "line": line}
                
                # Return exit code
                yield {"type": "exit", "code": process.exit_status}
                
        except Exception as e:
            logger.error(f"Command stream error: {e}")
            yield {"type": "error", "message": str(e)}


# Global connection manager instance
connection_manager = ConnectionManager()
