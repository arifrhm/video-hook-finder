"""Video cutting service using FFmpeg (Single Responsibility Principle)."""
import logging
from pathlib import Path
from typing import Optional

from app.utils.ffmpeg_wrapper import IFFmpegWrapper
from app.config import settings

logger = logging.getLogger(__name__)


class VideoCutter:
    """Handles video cutting operations (Single Responsibility Principle)."""
    
    def __init__(self, ffmpeg: IFFmpegWrapper):
        """Initialize with FFmpeg wrapper (Dependency Inversion Principle)."""
        self.ffmpeg = ffmpeg
    
    def cut_video(
        self,
        input_path: Path,
        output_path: Path,
        start_seconds: float,
        duration: int = None
    ) -> Path:
        """
        Cut video segment from start time.
        
        Args:
            input_path: Path to input video
            output_path: Path for output video
            start_seconds: Start time in seconds
            duration: Duration in seconds (default from config)
            
        Returns:
            Path to cut video
        """
        duration = duration or settings.window_duration
        
        logger.info(f"Cutting video: {input_path} -> {output_path}")
        logger.info(f"Start: {start_seconds}s, Duration: {duration}s")
        
        try:
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Cut video using FFmpeg
            self.ffmpeg.cut_video(input_path, output_path, start_seconds, duration)
            
            # Verify output file was created
            if output_path.exists():
                file_size = output_path.stat().st_size
                logger.info(f"Video cut successfully: {output_path} ({file_size} bytes)")
                return output_path
            else:
                raise RuntimeError("Output file was not created")
                
        except Exception as e:
            logger.error(f"Error cutting video: {e}")
            raise RuntimeError(f"Video cutting failed: {e}")
    
    def get_video_duration(self, video_path: Path) -> Optional[float]:
        """
        Get video duration in seconds.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Duration in seconds or None if error
        """
        try:
            import subprocess
            import json
            
            # Use ffprobe to get duration
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                str(video_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            duration = float(data["format"]["duration"])
            
            logger.info(f"Video duration: {duration}s")
            return duration
            
        except Exception as e:
            logger.error(f"Error getting video duration: {e}")
            return None
