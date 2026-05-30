"""
Pipeline Configuration Management

Manages YAML templates for all Deep Image Matching pipelines.
Provides API to list, load, and validate pipeline configurations.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class PipelineConfigManager:
    """Manages pipeline YAML configurations"""
    
    # Pipeline metadata
    PIPELINES = [
        {
            "id": "sift",
            "name": "SIFT + Kornia Matcher",
            "description": "Classic SIFT features with modern matcher (2-6h processing)",
            "extractor": "sift",
            "matcher": "kornia_matcher",
            "recommended": False
        },
        {
            "id": "superpoint+lightglue",
            "name": "SuperPoint + LightGlue",
            "description": "Fast and accurate learned feature matching (3-9h processing)",
            "extractor": "superpoint",
            "matcher": "lightglue",
            "recommended": False
        },
        {
            "id": "superpoint+lightglue_fast",
            "name": "SuperPoint + LightGlue Fast",
            "description": "Fast variant with NetVLAD retrieval (18min processing)",
            "extractor": "superpoint",
            "matcher": "lightglue",
            "recommended": False
        },
        {
            "id": "superpoint+superglue",
            "name": "SuperPoint + SuperGlue",
            "description": "Classic learned feature matching pipeline",
            "extractor": "superpoint",
            "matcher": "superglue",
            "recommended": False
        },
        {
            "id": "aliked+lightglue",
            "name": "ALIKED + LightGlue",
            "description": "Accurate and lightweight keypoint detector (2-3h processing)",
            "extractor": "aliked",
            "matcher": "lightglue",
            "recommended": False
        },
        {
            "id": "disk+lightglue",
            "name": "DISK + LightGlue",
            "description": "Dense invariant features with LightGlue matcher",
            "extractor": "disk",
            "matcher": "lightglue",
            "recommended": False
        },
        {
            "id": "liftfeat+kornia",
            "name": "LiftFeat + Kornia Matcher",
            "description": "Learned invariant feature transform (2-5h processing)",
            "extractor": "liftfeat",
            "matcher": "kornia_matcher",
            "recommended": False
        },
        {
            "id": "dedode+kornia",
            "name": "DeDoDe + Kornia Matcher",
            "description": "Detector-free dense matching (4-7h processing)",
            "extractor": "dedode",
            "matcher": "kornia_matcher",
            "recommended": False
        },
        {
            "id": "keynet",
            "name": "KeyNet + AffNet + HardNet",
            "description": "Multi-stage classical feature pipeline",
            "extractor": "keynet",
            "matcher": "kornia_matcher",
            "recommended": False
        },
        {
            "id": "loftr",
            "name": "LoFTR",
            "description": "Detector-free local feature matching (42min processing)",
            "extractor": "no_extractor",
            "matcher": "loftr",
            "recommended": False
        },
        {
            "id": "se2loftr",
            "name": "Se2-LoFTR",
            "description": "SE(2)-equivariant LoFTR variant (24min processing)",
            "extractor": "no_extractor",
            "matcher": "se2loftr",
            "recommended": False
        },
        {
            "id": "roma",
            "name": "RoMa",
            "description": "Robust dense feature matching (2h 55min processing)",
            "extractor": "no_extractor",
            "matcher": "roma",
            "recommended": False
        },
        {
            "id": "superpoint+lightglue+loftr",
            "name": "SuperPoint+LightGlue with LoFTR Fallback",
            "description": "Hybrid approach with LoFTR fallback (3h 8min processing)",
            "extractor": "superpoint",
            "matcher": "lightglue_loftr_fallback",
            "recommended": False
        }
    ]
    
    # Strategy options
    STRATEGIES = [
        {
            "id": "matching_lowres",
            "name": "Matching Lowres",
            "description": "Match on downsampled images first (fastest, recommended)"
        },
        {
            "id": "bruteforce",
            "name": "Brute Force",
            "description": "Match all image pairs (slow for large datasets)"
        },
        {
            "id": "sequential",
            "name": "Sequential",
            "description": "Match sequential images (for video or ordered images)"
        },
        {
            "id": "retrieval",
            "name": "Retrieval",
            "description": "Use image retrieval to find similar images first"
        },
        {
            "id": "custom_pairs",
            "name": "Custom Pairs",
            "description": "Provide custom image pairs file"
        }
    ]
    
    # Quality options
    QUALITY_OPTIONS = [
        {
            "id": "highest",
            "name": "Highest",
            "description": "Full resolution (slowest, best quality)"
        },
        {
            "id": "high",
            "name": "High",
            "description": "High resolution"
        },
        {
            "id": "medium",
            "name": "Medium",
            "description": "Medium resolution (recommended)"
        },
        {
            "id": "low",
            "name": "Low",
            "description": "Low resolution (faster)"
        },
        {
            "id": "lowest",
            "name": "Lowest",
            "description": "Lowest resolution (fastest)"
        }
    ]
    
    # Geometric verification options
    GEOM_VERIFICATION_OPTIONS = [
        "NONE",
        "PYDEGENSAC",
        "MAGSAC",
        "RANSAC",
        "LMEDS",
        "RHO",
        "USAC_DEFAULT",
        "USAC_PARALLEL",
        "USAC_FM_8PTS",
        "USAC_FAST",
        "USAC_ACCURATE",
        "USAC_PROSAC",
        "USAC_MAGSAC"
    ]
    
    def __init__(self, config_dir: str = "config"):
        """
        Initialize pipeline config manager
        
        Args:
            config_dir: Directory containing YAML config files
        """
        self.config_dir = Path(config_dir)
        if not self.config_dir.exists():
            logger.warning(f"Config directory not found: {config_dir}")
    
    def list_pipelines(self) -> List[Dict[str, Any]]:
        """
        Get list of all available pipelines
        
        Returns:
            List of pipeline metadata dictionaries
        """
        return self.PIPELINES
    
    def get_pipeline_info(self, pipeline_id: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata for specific pipeline
        
        Args:
            pipeline_id: Pipeline identifier
            
        Returns:
            Pipeline metadata or None if not found
        """
        for pipeline in self.PIPELINES:
            if pipeline["id"] == pipeline_id:
                return pipeline
        return None
    
    def load_template(self, pipeline_id: str) -> Optional[Dict[str, Any]]:
        """
        Load YAML template for pipeline
        
        Args:
            pipeline_id: Pipeline identifier
            
        Returns:
            Parsed YAML config or None if not found
        """
        # Try exact match first
        yaml_path = self.config_dir / f"{pipeline_id}.yaml"
        
        if not yaml_path.exists():
            logger.error(f"Config file not found: {yaml_path}")
            return None
        
        try:
            with open(yaml_path, 'r') as f:
                config = yaml.safe_load(f)
            
            logger.info(f"Loaded config template: {pipeline_id}")
            return config
            
        except Exception as e:
            logger.error(f"Failed to load config {pipeline_id}: {e}")
            return None
    
    def validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate pipeline configuration
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Validation result with success status and errors
        """
        errors = []
        warnings = []
        
        # Check required sections
        required_sections = ["general", "extractor", "matcher"]
        for section in required_sections:
            if section not in config:
                errors.append(f"Missing required section: {section}")
        
        # Validate general section
        if "general" in config:
            general = config["general"]
            
            # Check tile_size format
            if "tile_size" in general:
                tile_size = general["tile_size"]
                if isinstance(tile_size, str):
                    # Parse tuple string like "(2400, 2000)"
                    try:
                        if not (tile_size.startswith("(") and tile_size.endswith(")")):
                            warnings.append("tile_size should be a tuple like (2400, 2000)")
                    except:
                        pass
            
            # Check geom_verification
            if "geom_verification" in general:
                gv = str(general["geom_verification"]).upper()
                if gv not in self.GEOM_VERIFICATION_OPTIONS:
                    warnings.append(f"Unknown geom_verification: {gv}")
        
        # Validate extractor section
        if "extractor" in config:
            extractor = config["extractor"]
            if "name" not in extractor:
                errors.append("Extractor section missing 'name' field")
        
        # Validate matcher section
        if "matcher" in config:
            matcher = config["matcher"]
            if "name" not in matcher:
                errors.append("Matcher section missing 'name' field")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
    
    def config_to_yaml(self, config: Dict[str, Any]) -> str:
        """
        Convert config dictionary to YAML string
        
        Args:
            config: Configuration dictionary
            
        Returns:
            YAML string
        """
        try:
            return yaml.dump(config, default_flow_style=False, sort_keys=False)
        except Exception as e:
            logger.error(f"Failed to convert config to YAML: {e}")
            return ""
    
    def yaml_to_config(self, yaml_str: str) -> Optional[Dict[str, Any]]:
        """
        Parse YAML string to config dictionary
        
        Args:
            yaml_str: YAML string
            
        Returns:
            Configuration dictionary or None if invalid
        """
        try:
            config = yaml.safe_load(yaml_str)
            return config
        except Exception as e:
            logger.error(f"Failed to parse YAML: {e}")
            return None
    
    def get_strategies(self) -> List[Dict[str, Any]]:
        """Get list of matching strategies"""
        return self.STRATEGIES
    
    def get_quality_options(self) -> List[Dict[str, Any]]:
        """Get list of quality options"""
        return self.QUALITY_OPTIONS
    
    def get_geom_verification_options(self) -> List[str]:
        """Get list of geometric verification options"""
        return self.GEOM_VERIFICATION_OPTIONS
    
    def build_command(
        self,
        pipeline_id: str,
        strategy: str = "matching_lowres",
        quality: str = "medium",
        tiling: bool = False,
        overlap: Optional[int] = None
    ) -> str:
        """
        Build Deep Image Matching command
        
        Args:
            pipeline_id: Pipeline identifier
            strategy: Matching strategy
            quality: Image quality
            tiling: Enable tiling
            overlap: Overlap for sequential matching
            
        Returns:
            Command string
        """
        cmd_parts = [
            "python", "-m", "deep_image_matching",
            "--dir", "/workspace",
            "--pipeline", pipeline_id,
            "--config", f"/workspace/yaml/{pipeline_id}.yaml",
            "--images", "/workspace/images",
            "--strategy", strategy,
            "--quality", quality
        ]
        
        if tiling:
            cmd_parts.append("--tiling")
        
        if strategy == "sequential" and overlap is not None:
            cmd_parts.extend(["--overlap", str(overlap)])
        
        cmd_parts.append("-V")  # Verbose logging
        
        return " ".join(cmd_parts)


# Global instance
pipeline_config_manager = PipelineConfigManager()
