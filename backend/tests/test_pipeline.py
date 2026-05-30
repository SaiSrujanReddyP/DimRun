import pytest
from app.models import PipelineConfig, PipelineType, StrategyType, QualityType
from app.pipeline import PipelineRunner


def test_build_command_basic():
    """Test basic command building"""
    config = PipelineConfig(
        pipeline=PipelineType.SUPERPOINT_LIGHTGLUE,
        strategy=StrategyType.MATCHING_LOWRES,
        quality=QualityType.MEDIUM,
        tiling=False
    )
    
    command = PipelineRunner.build_command("test-run-id", config)
    
    assert "python -m deep_image_matching" in command
    assert "--pipeline superpoint+lightglue" in command
    assert "--strategy matching_lowres" in command
    assert "--quality medium" in command
    assert "--dir /workspace/runs/test-run-id" in command


def test_build_command_with_overlap():
    """Test command building with overlap for sequential strategy"""
    config = PipelineConfig(
        pipeline=PipelineType.ROMA,
        strategy=StrategyType.SEQUENTIAL,
        quality=QualityType.HIGH,
        overlap=10,
        tiling=False
    )
    
    command = PipelineRunner.build_command("test-run-id", config)
    
    assert "--overlap 10" in command
    assert "--strategy sequential" in command


def test_build_command_with_tiling():
    """Test command building with tiling enabled"""
    config = PipelineConfig(
        pipeline=PipelineType.LOFTR,
        strategy=StrategyType.BRUTEFORCE,
        quality=QualityType.HIGHEST,
        tiling=True
    )
    
    command = PipelineRunner.build_command("test-run-id", config)
    
    assert "--tiling" in command


def test_build_command_no_overlap_for_non_sequential():
    """Test that overlap is not added for non-sequential strategies"""
    config = PipelineConfig(
        pipeline=PipelineType.DISK_LIGHTGLUE,
        strategy=StrategyType.BRUTEFORCE,
        quality=QualityType.LOW,
        overlap=5,  # Should be ignored
        tiling=False
    )
    
    command = PipelineRunner.build_command("test-run-id", config)
    
    assert "--overlap" not in command
