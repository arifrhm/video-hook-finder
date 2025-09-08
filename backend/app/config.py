"""Configuration settings for the Video Hook Finder application."""
import os
from pathlib import Path
from typing import Optional

from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Configuration
    app_name: str = "Video Hook Finder"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # File paths
    upload_dir: Path = Path("/tmp/uploads")
    output_dir: Path = Path("/tmp/outputs")
    clips_dir: Path = Path("/tmp/clips")
    
    # FFmpeg configuration
    ffmpeg_path: str = "ffmpeg"
    ffmpeg_threads: int = 4
    
    # Processing configuration
    frame_fps: int = 1
    window_duration: int = 8  # seconds
    audio_sample_rate: int = 44100
    
    # Scoring weights
    motion_weight: float = 0.4
    audio_weight: float = 0.4
    clip_weight: float = 0.1
    emotion_weight: float = 0.1
    
    # Optional analyzers
    enable_clip_analysis: bool = False
    enable_emotion_analysis: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Ensure directories exist
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.output_dir.mkdir(parents=True, exist_ok=True)
settings.clips_dir.mkdir(parents=True, exist_ok=True)
