from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
import aiofiles
import logging
import uuid
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import json

from .models import (
    RunRequest, RunResponse, RunInfo, RunStatus, HealthResponse,
    SetupStatus, SetupResponse, SetupCheckResponse,
    PipelineInfo, StrategyInfo, QualityInfo, PipelineTemplate,
    PipelineValidationResult, PipelineExecutionRequest
)
from .config import settings
from .runpod_client import runpod_client
from .pipeline import PipelineRunner
from .setup import EnvironmentSetup
from .connection import connection_manager, ConnectionDetails
from .pipeline_configs import pipeline_config_manager

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory storage
runs_db: Dict[str, RunInfo] = {}


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check API and RunPod connection health"""
    try:
        connected = await runpod_client.connect()
        
        if connected:
            gpu_info = await runpod_client.check_gpu()
            return HealthResponse(
                status="healthy",
                runpod_connected=True,
                gpu_available=gpu_info.get("available", False),
                message=f"Connected to RunPod. GPU: {gpu_info.get('name', 'N/A')}"
            )
        else:
            return HealthResponse(
                status="degraded",
                runpod_connected=False,
                gpu_available=False,
                message="Failed to connect to RunPod"
            )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            runpod_connected=False,
            gpu_available=False,
            message=str(e)
        )


@router.get("/setup/check", response_model=SetupCheckResponse)
async def check_setup():
    """Check if RunPod environment is set up"""
    try:
        # Ensure connection
        if not connection_manager.is_connected:
            raise HTTPException(
                status_code=400,
                detail="Not connected to RunPod. Please connect first."
            )
        
        env_status = await EnvironmentSetup.check_environment()
        
        # Log workspace contents for debugging
        logger.info(f"Workspace contents:\n{env_status.get('workspace_contents', 'N/A')}")
        
        return SetupCheckResponse(
            dim_installed=env_status.get("dim_installed", False),
            workspace_ready=env_status.get("workspace_ready", False),
            gpu_available=env_status.get("gpu_available", False),
            message="Environment status retrieved successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Setup check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/setup/debug")
async def debug_setup():
    """Debug endpoint to see actual workspace contents"""
    try:
        if not connection_manager.is_connected:
            raise HTTPException(
                status_code=400,
                detail="Not connected to RunPod. Please connect first."
            )
        
        # Get workspace listing
        result = await connection_manager.execute_command("ls -la /workspace/")
        
        # Check DIM directory specifically
        dim_check = await connection_manager.execute_command(
            "test -d /workspace/deep-image-matching && echo 'EXISTS' || echo 'NOT_EXISTS'"
        )
        
        # Check subdirectories
        dirs_check = await connection_manager.execute_command(
            "ls -la /workspace/images /workspace/yaml /workspace/runs 2>&1 || echo 'DIRS_NOT_FOUND'"
        )
        
        return {
            "workspace_listing": result.get("stdout", ""),
            "dim_check": dim_check.get("stdout", ""),
            "dirs_check": dirs_check.get("stdout", ""),
            "workspace_listing_success": result.get("success", False),
            "dim_check_exit_code": dim_check.get("exit_status", -1),
            "dirs_check_exit_code": dirs_check.get("exit_status", -1)
        }
        
    except Exception as e:
        logger.error(f"Debug check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/setup/install", response_model=SetupResponse)
async def start_setup(reinstall: bool = False):
    """Start environment setup (returns immediately, use WebSocket for logs)"""
    try:
        return SetupResponse(
            status=SetupStatus.IN_PROGRESS,
            message="Setup started. Connect to WebSocket for logs.",
            dim_installed=False,
            workspace_ready=False
        )
    except Exception as e:
        logger.error(f"Failed to start setup: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/ws/setup")
async def websocket_setup(websocket: WebSocket, reinstall: bool = False):
    """WebSocket endpoint for environment setup with real-time logs"""
    await websocket.accept()
    
    try:
        await websocket.send_json({"status": "starting", "message": "Starting environment setup..."})
        
        # Check connection
        if not connection_manager.is_connected:
            await websocket.send_json({
                "status": "failed",
                "error": "Not connected to RunPod. Please connect first."
            })
            await websocket.close()
            return
        
        # Execute setup and stream logs
        async for log in EnvironmentSetup.setup_environment(reinstall=reinstall):
            await websocket.send_json({"type": "log", "message": log})
        
        # Final status check
        env_status = await EnvironmentSetup.check_environment()
        
        if env_status.get("dim_installed") and env_status.get("workspace_ready"):
            await websocket.send_json({
                "status": "completed",
                "message": "Environment setup completed successfully!",
                "dim_installed": True,
                "workspace_ready": True,
                "gpu_available": env_status.get("gpu_available", False)
            })
        else:
            await websocket.send_json({
                "status": "failed",
                "message": "Setup completed with errors. Please check logs.",
                "dim_installed": env_status.get("dim_installed", False),
                "workspace_ready": env_status.get("workspace_ready", False),
                "gpu_available": env_status.get("gpu_available", False)
            })
        
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected during setup")
        
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        await websocket.send_json({
            "status": "failed",
            "error": str(e)
        })
    
    finally:
        await websocket.close()


@router.post("/upload", response_model=RunResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """Upload ZIP file containing images"""
    # Validate file extension
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Only ZIP files are allowed")
    
    # Generate run ID
    run_id = str(uuid.uuid4())
    
    # Save uploaded file
    upload_path = Path(settings.upload_dir) / f"{run_id}.zip"
    
    try:
        async with aiofiles.open(upload_path, 'wb') as f:
            content = await file.read()
            
            # Check file size
            if len(content) > settings.max_upload_size:
                raise HTTPException(
                    status_code=413,
                    detail=f"File too large. Max size: {settings.max_upload_size} bytes"
                )
            
            await f.write(content)
        
        logger.info(f"Uploaded file saved: {upload_path}")
        
        return RunResponse(
            run_id=run_id,
            status=RunStatus.PENDING,
            message="File uploaded successfully",
            created_at=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/run/{run_id}", response_model=RunResponse)
async def start_run(run_id: str, request: RunRequest):
    """Start pipeline execution for uploaded dataset"""
    upload_path = Path(settings.upload_dir) / f"{run_id}.zip"
    
    if not upload_path.exists():
        raise HTTPException(status_code=404, detail="Upload not found")
    
    # Store run info
    runs_db[run_id] = RunInfo(
        run_id=run_id,
        status=RunStatus.PENDING,
        config=request.config,
        dataset_name=request.dataset_name,
        created_at=datetime.now(),
        completed_at=None,
        error_message=None,
        result_path=None
    )
    
    return RunResponse(
        run_id=run_id,
        status=RunStatus.PENDING,
        message="Run queued for execution",
        created_at=datetime.now()
    )


@router.get("/runs", response_model=list[RunInfo])
async def list_runs():
    """List all runs"""
    return list(runs_db.values())


@router.get("/runs/{run_id}", response_model=RunInfo)
async def get_run(run_id: str):
    """Get run information"""
    if run_id not in runs_db:
        raise HTTPException(status_code=404, detail="Run not found")
    return runs_db[run_id]


@router.get("/download/{run_id}")
async def download_results(run_id: str):
    """Download results archive"""
    if run_id not in runs_db:
        raise HTTPException(status_code=404, detail="Run not found")
    
    run_info = runs_db[run_id]
    
    if run_info.status != RunStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Run not completed")
    
    result_path = Path(settings.results_dir) / f"results_{run_id}.tar.gz"
    
    if not result_path.exists():
        # Download from RunPod if not cached locally
        try:
            await PipelineRunner.download_results(run_id, str(result_path))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to download results: {e}")
    
    return FileResponse(
        path=result_path,
        filename=f"results_{run_id}.tar.gz",
        media_type="application/gzip"
    )


@router.websocket("/ws/logs/{run_id}")
async def websocket_logs(websocket: WebSocket, run_id: str):
    """WebSocket endpoint for streaming logs"""
    await websocket.accept()
    
    if run_id not in runs_db:
        await websocket.send_json({"error": "Run not found"})
        await websocket.close()
        return
    
    run_info = runs_db[run_id]
    upload_path = Path(settings.upload_dir) / f"{run_id}.zip"
    
    try:
        # Update status
        run_info.status = RunStatus.UPLOADING
        await websocket.send_json({"status": "uploading", "message": "Connecting to RunPod..."})
        
        # Check connection
        if not connection_manager.is_connected:
            await websocket.send_json({
                "status": "failed",
                "error": "Not connected to RunPod. Please connect first."
            })
            await websocket.close()
            return
        
        # Prepare workspace and upload
        async for log in PipelineRunner.prepare_run(run_id, str(upload_path)):
            await websocket.send_json({"type": "log", "message": log})
        
        # Update status
        run_info.status = RunStatus.PROCESSING
        await websocket.send_json({"status": "processing", "message": "Starting pipeline..."})
        
        # Execute pipeline
        async for log in PipelineRunner.run_pipeline(run_id, run_info.config):
            await websocket.send_json({"type": "log", "message": log})
        
        # Update status
        run_info.status = RunStatus.COMPLETED
        run_info.completed_at = datetime.now()
        run_info.result_path = f"/download/{run_id}"
        
        await websocket.send_json({
            "status": "completed",
            "message": "Pipeline completed successfully!",
            "download_url": f"/download/{run_id}"
        })
        
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for run {run_id}")
        run_info.status = RunStatus.CANCELLED
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        run_info.status = RunStatus.FAILED
        run_info.error_message = str(e)
        
        await websocket.send_json({
            "status": "failed",
            "error": str(e)
        })
    
    finally:
        await websocket.close()



@router.get("/config/validate")
async def validate_config():
    """Validate configuration and return report"""
    from .config_validator import ConfigValidator
    
    report = ConfigValidator.get_validation_report()
    
    return {
        "valid": report["valid"],
        "issues": report["issues"],
        "env_file_exists": report["env_file_exists"],
        "example_file_exists": report["example_file_exists"],
        "current_settings": {
            "allowed_extensions": settings.allowed_extensions,
            "cors_origins": settings.cors_origins,
            "upload_dir": settings.upload_dir,
            "results_dir": settings.results_dir,
        }
    }


@router.post("/config/create-env")
async def create_env_file():
    """Create .env file from .env.example"""
    from .config_validator import ConfigValidator
    
    if os.path.exists(".env"):
        raise HTTPException(
            status_code=400,
            detail=".env file already exists. Delete it first if you want to recreate it."
        )
    
    success = ConfigValidator.create_default_env()
    
    if success:
        return {
            "success": True,
            "message": ".env file created from .env.example. Please update it with your settings."
        }
    else:
        raise HTTPException(
            status_code=500,
            detail="Failed to create .env file. Make sure .env.example exists."
        )



# ============================================================================
# RunPod Connection Management Endpoints
# ============================================================================

@router.get("/connection/status")
async def get_connection_status():
    """Get current connection status"""
    details = connection_manager.details
    
    # Extract pod ID from host if it's a proxy connection
    pod_id = None
    if details and details.host:
        # Check if it's a proxy hostname (e.g., abc123xyz.proxy.runpod.net)
        if ".proxy.runpod.net" in details.host:
            pod_id = details.host.split(".proxy.runpod.net")[0]
        elif ".runpod.io" in details.host:
            # Handle other RunPod hostname patterns
            pod_id = details.host.split(".")[0]
    
    return {
        "connected": connection_manager.is_connected,
        "message": "Connected" if connection_manager.is_connected else "Not connected",
        "details": {
            "host": details.host if details else None,
            "port": details.port if details else None,
            "username": details.username if details else None,
            "pod_id": pod_id
        } if connection_manager.is_connected else None
    }


@router.post("/connection/connect")
async def connect_to_runpod(details: ConnectionDetails):
    """
    Connect to RunPod instance with provided credentials
    
    Args:
        details: SSH connection details (host, port, username, private key)
        
    Returns:
        Connection result with success status and message
    """
    try:
        result = await connection_manager.connect(details)
        return result
    except Exception as e:
        logger.error(f"Connection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/connection/test")
async def test_runpod_connection(details: ConnectionDetails):
    """
    Test SSH connection without storing it
    
    Args:
        details: SSH connection details to test
        
    Returns:
        Test results with environment checks
    """
    try:
        result = await connection_manager.test_connection(details)
        return result
    except Exception as e:
        logger.error(f"Connection test failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/connection/disconnect")
async def disconnect_from_runpod():
    """Disconnect from RunPod instance"""
    try:
        await connection_manager.disconnect()
        return {
            "success": True,
            "message": "Disconnected successfully"
        }
    except Exception as e:
        logger.error(f"Disconnect failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/connection/gpu")
async def check_gpu_status():
    """
    Check GPU status on connected RunPod instance
    
    Returns:
        GPU information from nvidia-smi
    """
    try:
        if not connection_manager.is_connected:
            raise HTTPException(
                status_code=400,
                detail="Not connected to RunPod. Please connect first."
            )
        
        gpu_output = await connection_manager.check_gpu()
        
        return {
            "success": True,
            "output": gpu_output
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"GPU check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/connection/execute")
async def execute_command(command: str, timeout: int = 300):
    """
    Execute command on connected RunPod instance
    
    Args:
        command: Command to execute
        timeout: Command timeout in seconds (default: 300)
        
    Returns:
        Command output and exit status
    """
    try:
        if not connection_manager.is_connected:
            raise HTTPException(
                status_code=400,
                detail="Not connected to RunPod. Please connect first."
            )
        
        result = await connection_manager.execute_command(command, timeout)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Command execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))



@router.post("/connection/test-key")
async def test_key_import(details: ConnectionDetails):
    """
    Test if private key can be imported (for debugging)
    
    Args:
        details: Connection details with private key
        
    Returns:
        Key import test results
    """
    try:
        import asyncssh
        
        # Clean up the key
        private_key_str = details.privateKey.strip()
        
        # Get first and last lines
        lines = private_key_str.split('\n')
        first_line = lines[0] if lines else "empty"
        last_line = lines[-1] if len(lines) > 1 else "no last line"
        
        # Try to import
        try:
            client_key = asyncssh.import_private_key(private_key_str)
            key_type = type(client_key).__name__
            
            return {
                "success": True,
                "message": f"✅ Key imported successfully!\n\nKey type: {key_type}\nFirst line: {first_line}\nLast line: {last_line}\nTotal lines: {len(lines)}",
                "key_type": key_type,
                "first_line": first_line,
                "last_line": last_line,
                "line_count": len(lines)
            }
        except ValueError as e:
            return {
                "success": False,
                "message": f"❌ Key import failed (ValueError)\n\nError: {str(e)}\n\nFirst line: {first_line}\nLast line: {last_line}\nTotal lines: {len(lines)}\n\nPlease ensure you've copied the entire key including header and footer.",
                "error": str(e),
                "first_line": first_line,
                "last_line": last_line,
                "line_count": len(lines)
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"❌ Key import failed\n\nError: {str(e)}\n\nFirst line: {first_line}\nLast line: {last_line}",
                "error": str(e),
                "first_line": first_line,
                "last_line": last_line,
                "line_count": len(lines)
            }
            
    except Exception as e:
        logger.error(f"Key test failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Pipeline Configuration Endpoints
# ============================================================================

@router.get("/pipelines", response_model=List[PipelineInfo])
async def list_pipelines():
    """
    Get list of all available pipelines
    
    Returns:
        List of pipeline metadata
    """
    try:
        pipelines = pipeline_config_manager.list_pipelines()
        return pipelines
    except Exception as e:
        logger.error(f"Failed to list pipelines: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipelines/{pipeline_id}/template", response_model=PipelineTemplate)
async def get_pipeline_template(pipeline_id: str):
    """
    Get YAML template for specific pipeline
    
    Args:
        pipeline_id: Pipeline identifier (e.g., "superpoint+lightglue")
        
    Returns:
        Pipeline template with config dict and YAML string
    """
    try:
        # Load config
        config = pipeline_config_manager.load_template(pipeline_id)
        
        if config is None:
            raise HTTPException(
                status_code=404,
                detail=f"Pipeline template not found: {pipeline_id}"
            )
        
        # Convert to YAML string
        yaml_str = pipeline_config_manager.config_to_yaml(config)
        
        return PipelineTemplate(
            pipeline_id=pipeline_id,
            config=config,
            yaml_str=yaml_str
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get template for {pipeline_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipelines/validate", response_model=PipelineValidationResult)
async def validate_pipeline_config(config: dict):
    """
    Validate pipeline configuration
    
    Args:
        config: Configuration dictionary to validate
        
    Returns:
        Validation result with errors and warnings
    """
    try:
        result = pipeline_config_manager.validate_config(config)
        return PipelineValidationResult(**result)
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipelines/yaml-to-config")
async def convert_yaml_to_config(yaml_str: str):
    """
    Convert YAML string to config dictionary
    
    Args:
        yaml_str: YAML string
        
    Returns:
        Configuration dictionary
    """
    try:
        config = pipeline_config_manager.yaml_to_config(yaml_str)
        
        if config is None:
            raise HTTPException(
                status_code=400,
                detail="Invalid YAML format"
            )
        
        return {"config": config}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"YAML parsing failed: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid YAML: {str(e)}")


@router.post("/pipelines/config-to-yaml")
async def convert_config_to_yaml(config: dict):
    """
    Convert config dictionary to YAML string
    
    Args:
        config: Configuration dictionary
        
    Returns:
        YAML string
    """
    try:
        yaml_str = pipeline_config_manager.config_to_yaml(config)
        return {"yaml": yaml_str}
    except Exception as e:
        logger.error(f"YAML conversion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipelines/strategies", response_model=List[StrategyInfo])
async def get_strategies():
    """
    Get list of matching strategies
    
    Returns:
        List of strategy options
    """
    try:
        strategies = pipeline_config_manager.get_strategies()
        return strategies
    except Exception as e:
        logger.error(f"Failed to get strategies: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipelines/quality-options", response_model=List[QualityInfo])
async def get_quality_options():
    """
    Get list of quality options
    
    Returns:
        List of quality options
    """
    try:
        options = pipeline_config_manager.get_quality_options()
        return options
    except Exception as e:
        logger.error(f"Failed to get quality options: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipelines/geom-verification-options")
async def get_geom_verification_options():
    """
    Get list of geometric verification options
    
    Returns:
        List of geometric verification methods
    """
    try:
        options = pipeline_config_manager.get_geom_verification_options()
        return {"options": options}
    except Exception as e:
        logger.error(f"Failed to get geom verification options: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipelines/execute")
async def execute_pipeline(request: PipelineExecutionRequest):
    """
    Execute pipeline with custom configuration
    
    Args:
        request: Pipeline execution request with config and options
        
    Returns:
        Execution status and run ID
    """
    try:
        if not connection_manager.is_connected:
            raise HTTPException(
                status_code=400,
                detail="Not connected to RunPod. Please connect first."
            )
        
        # Validate config
        validation = pipeline_config_manager.validate_config(request.config)
        if not validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid configuration: {', '.join(validation['errors'])}"
            )
        
        # Convert config to YAML
        yaml_str = pipeline_config_manager.config_to_yaml(request.config)
        
        # Save YAML to RunPod
        yaml_path = f"/workspace/yaml/{request.pipeline_id}.yaml"
        
        # Create yaml directory if it doesn't exist
        await connection_manager.execute_command("mkdir -p /workspace/yaml")
        
        # Write YAML file to RunPod
        await connection_manager.write_file(yaml_path, yaml_str)
        logger.info(f"Uploaded config to {yaml_path}")
        
        # Build command
        command = pipeline_config_manager.build_command(
            pipeline_id=request.pipeline_id,
            strategy=request.strategy,
            quality=request.quality,
            tiling=request.tiling,
            overlap=request.overlap
        )
        
        # Generate run ID
        run_id = str(uuid.uuid4())
        
        # Store run info
        runs_db[run_id] = RunInfo(
            run_id=run_id,
            status=RunStatus.PENDING,
            config=None,  # We'll use the new config format
            dataset_name=request.pipeline_id,
            created_at=datetime.now(),
            completed_at=None,
            error_message=None,
            result_path=None
        )
        
        return {
            "success": True,
            "run_id": run_id,
            "message": "Pipeline ready to execute. Connect to WebSocket for logs.",
            "command": command,
            "yaml_path": yaml_path
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/ws/pipeline/{run_id}")
async def websocket_pipeline_execution(websocket: WebSocket, run_id: str):
    """
    WebSocket endpoint for pipeline execution with real-time logs
    
    Args:
        run_id: Run identifier
    """
    await websocket.accept()
    
    if run_id not in runs_db:
        await websocket.send_json({"error": "Run not found"})
        await websocket.close()
        return
    
    run_info = runs_db[run_id]
    
    try:
        if not connection_manager.is_connected:
            await websocket.send_json({
                "status": "failed",
                "error": "Not connected to RunPod"
            })
            await websocket.close()
            return
        
        # Update status
        run_info.status = RunStatus.PROCESSING
        await websocket.send_json({
            "status": "processing",
            "message": "Starting pipeline execution..."
        })
        
        # Get the command from the dataset_name (we stored pipeline_id there)
        pipeline_id = run_info.dataset_name
        yaml_path = f"/workspace/yaml/{pipeline_id}.yaml"
        
        # Build command (we need to reconstruct it or store it)
        # For now, use a basic command
        command = f"python -m deep_image_matching --dir /workspace --pipeline {pipeline_id} --config {yaml_path} --images /workspace/images -V"
        
        await websocket.send_json({
            "type": "log",
            "message": f"Executing: {command}"
        })
        
        # Execute command and stream output
        async for output in connection_manager.execute_command_stream(command):
            if output["type"] == "stdout":
                await websocket.send_json({
                    "type": "log",
                    "message": output["line"]
                })
            elif output["type"] == "stderr":
                await websocket.send_json({
                    "type": "log",
                    "message": f"[ERROR] {output['line']}"
                })
            elif output["type"] == "exit":
                if output["code"] == 0:
                    run_info.status = RunStatus.COMPLETED
                    run_info.completed_at = datetime.now()
                    run_info.result_path = f"/download/{run_id}"
                    
                    await websocket.send_json({
                        "status": "completed",
                        "message": "Pipeline completed successfully!",
                        "download_url": f"/download/{run_id}"
                    })
                else:
                    run_info.status = RunStatus.FAILED
                    run_info.error_message = f"Pipeline exited with code {output['code']}"
                    
                    await websocket.send_json({
                        "status": "failed",
                        "error": f"Pipeline failed with exit code {output['code']}"
                    })
            elif output["type"] == "error":
                run_info.status = RunStatus.FAILED
                run_info.error_message = output["message"]
                
                await websocket.send_json({
                    "status": "failed",
                    "error": output["message"]
                })
        
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for run {run_id}")
        run_info.status = RunStatus.CANCELLED
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        run_info.status = RunStatus.FAILED
        run_info.error_message = str(e)
        
        await websocket.send_json({
            "status": "failed",
            "error": str(e)
        })
    
    finally:
        await websocket.close()
