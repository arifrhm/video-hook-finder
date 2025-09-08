"""FFmpeg wrapper with interface definitions following SOLID principles."""
import subprocess
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional

from app.config import settings

logger = logging.getLogger(__name__)


class IFFmpegWrapper(ABC):
    """Interface for FFmpeg operations (Interface Segregation Principle)."""
    
    @abstractmethod
    def run(self, args: List[str]) -> subprocess.CompletedProcess:
        """Run FFmpeg with given arguments."""
        pass
    
    @abstractmethod
    def extract_frames(self, video_path: Path, output_dir: Path, fps: int = 1) -> Path:
        """Extract frames from video."""
        pass
    
    @abstractmethod
    def extract_audio(self, video_path: Path, output_path: Path) -> Path:
        """Extract audio from video."""
        pass
    
    @abstractmethod
    def cut_video(self, input_path: Path, output_path: Path, start: float, duration: int) -> Path:
        """Cut video segment."""
        pass


class FFmpegWrapper(IFFmpegWrapper):
    """Concrete implementation of FFmpeg wrapper (Single Responsibility Principle)."""
    
    def __init__(self, ffmpeg_path: str = None, threads: int = None):
        self.ffmpeg_path = ffmpeg_path or settings.ffmpeg_path
        self.threads = threads or settings.ffmpeg_threads
    
    def run(self, args: List[str]) -> subprocess.CompletedProcess:
        """Run FFmpeg with given arguments."""
        cmd = [self.ffmpeg_path] + args
        logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            return result
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg failed: {e.stderr}")
            raise RuntimeError(f"FFmpeg execution failed: {e.stderr}")
    
    def extract_frames(self, video_path: Path, output_dir: Path, fps: int = 1) -> Path:
        """Extract frames from video at specified FPS."""
        output_dir.mkdir(parents=True, exist_ok=True)
        frame_pattern = output_dir / "frame_%04d.jpg"
        
        args = [
            "-i", str(video_path),
            "-vf", f"fps={fps}",
            "-threads", str(self.threads),
            str(frame_pattern)
        ]
        
        self.run(args)
        return output_dir
    
    def extract_audio(self, video_path: Path, output_path: Path) -> Path:
        """Extract audio from video as WAV file."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        args = [
            "-i", str(video_path),
            "-vn",  # No video
            "-acodec", "pcm_s16le",
            "-ar", str(settings.audio_sample_rate),
            "-threads", str(self.threads),
            str(output_path)
        ]
        
        self.run(args)
        return output_path
    
    def cut_video(self, input_path: Path, output_path: Path, start: float, duration: int) -> Path:
        """Cut video segment using stream copy for speed."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        args = [
            "-ss", str(start),
            "-i", str(input_path),
            "-t", str(duration),
            "-c", "copy",  # Stream copy for speed
            "-avoid_negative_ts", "make_zero",
            str(output_path)
        ]
        
        self.run(args)
        return output_path
