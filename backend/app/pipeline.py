import logging
from typing import AsyncIterator
from pathlib import Path
from .models import PipelineConfig, RunStatus
from .runpod_client import runpod_client
from .config import settings

logger = logging.getLogger(__name__)


class PipelineRunner:
    """Handles Deep Image Matching pipeline execution"""
    
    @staticmethod
    def build_command(run_id: str, config: PipelineConfig) -> str:
        """Build the DIM command from configuration"""
        run_dir = f"{settings.runpod_runs_dir}/{run_id}"
        images_dir = settings.runpod_images_dir
        yaml_dir = settings.runpod_yaml_dir
        
        # Base command
        cmd_parts = [
            "python -m deep_image_matching",
            f"--dir {run_dir}",
            f"--pipeline {config.pipeline.value}",
            f"--images {images_dir}",
            f"--strategy {config.strategy.value}",
            f"--quality {config.quality.value}"
        ]
        
        # Add config YAML if exists
        config_yaml = f"{yaml_dir}/{config.pipeline.value}.yaml"
        cmd_parts.append(f"--config {config_yaml}")
        
        # Add camera options if specified
        if config.camera_options:
            cmd_parts.append(f"--camera_options {config.camera_options}")
        else:
            # Default camera options
            cmd_parts.append(f"--camera_options {yaml_dir}/cameras.yaml")
        
        # Add overlap for sequential strategy
        if config.strategy.value == "sequential" and config.overlap:
            cmd_parts.append(f"--overlap {config.overlap}")
        
        # Add tiling if enabled
        if config.tiling:
            cmd_parts.append("--tiling")
        
        return " ".join(cmd_parts)
    
    @staticmethod
    async def run_pipeline(run_id: str, config: PipelineConfig) -> AsyncIterator[str]:
        """Execute pipeline and stream logs"""
        try:
            # Build command
            command = PipelineRunner.build_command(run_id, config)
            logger.info(f"Executing command: {command}")
            
            yield f"Starting pipeline: {config.pipeline.value}"
            yield f"Strategy: {config.strategy.value}"
            yield f"Quality: {config.quality.value}"
            yield f"Command: {command}"
            yield "---"
            
            # Execute command and stream output
            async for line in runpod_client.execute_command_stream(command):
                yield line
            
            yield "---"
            yield "Pipeline execution completed"
            
            # Cleanup debug folders
            run_dir = f"{settings.runpod_runs_dir}/{run_id}"
            yield "Cleaning up debug folders..."
            await runpod_client.cleanup_debug_folders(run_dir)
            
            # Compress results
            yield "Compressing results..."
            result_archive = f"{settings.runpod_workspace}/results_{run_id}.tar.gz"
            await runpod_client.compress_results(run_dir, result_archive)
            
            yield f"Results compressed to: {result_archive}"
            yield "Pipeline completed successfully!"
            
        except Exception as e:
            logger.error(f"Pipeline execution failed: {e}")
            yield f"ERROR: {str(e)}"
            raise
    
    @staticmethod
    async def prepare_run(run_id: str, zip_path: str) -> AsyncIterator[str]:
        """Prepare workspace and upload files"""
        try:
            yield "Preparing workspace..."
            await runpod_client.prepare_workspace(run_id)
            
            # Create uploads directory if it doesn't exist
            yield "Creating uploads directory..."
            await runpod_client.execute_command(f"mkdir -p {settings.runpod_uploads_dir}")
            
            yield "Uploading images..."
            # Store in workspace/uploads directory
            remote_zip = f"{settings.runpod_uploads_dir}/upload_{run_id}.zip"
            await runpod_client.upload_file(zip_path, remote_zip)
            
            yield "Extracting images..."
            await runpod_client.unzip_images(remote_zip, settings.runpod_images_dir)
            
            yield "Workspace ready!"
            
        except Exception as e:
            logger.error(f"Failed to prepare run: {e}")
            yield f"ERROR: {str(e)}"
            raise
    
    @staticmethod
    async def download_results(run_id: str, local_path: str):
        """Download results from RunPod"""
        remote_archive = f"{settings.runpod_workspace}/results_{run_id}.tar.gz"
        await runpod_client.download_file(remote_archive, local_path)
