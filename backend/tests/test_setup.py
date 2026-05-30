import pytest
from app.setup import EnvironmentSetup


def test_setup_script_exists():
    """Test that setup script is defined"""
    assert EnvironmentSetup.SETUP_SCRIPT is not None
    assert "deep-image-matching" in EnvironmentSetup.SETUP_SCRIPT
    assert "nvidia-smi" in EnvironmentSetup.SETUP_SCRIPT


def test_reinstall_script_exists():
    """Test that reinstall script is defined"""
    assert EnvironmentSetup.REINSTALL_SCRIPT is not None
    assert "rm -rf deep-image-matching" in EnvironmentSetup.REINSTALL_SCRIPT


def test_setup_script_has_required_commands():
    """Test that setup script contains all required commands"""
    script = EnvironmentSetup.SETUP_SCRIPT
    
    # Check for required commands
    assert "apt update" in script
    assert "git clone" in script
    assert "pip install" in script
    assert "mkdir -p" in script
    assert "nvidia-smi" in script


def test_setup_creates_required_directories():
    """Test that setup script creates required directories"""
    script = EnvironmentSetup.SETUP_SCRIPT
    
    assert "/workspace/images" in script
    assert "/workspace/yaml" in script
    assert "/workspace/runs" in script
