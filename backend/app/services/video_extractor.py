"""Video extraction service following Single Responsibility Principle."""
import logging
from pathlib import Path
from typing import Tuple

from app.utils.ffmpeg_wrapper import IFFmpegWrapper

logger = logging.getLogger(__name__)


class VideoExtractor:
    """Handles video frame and audio extraction (Single Responsibility Principle)."""
    
    def __init__(self, ffmpeg: IFFmpegWrapper):
        """Initialize with FFmpeg wrapper (Dependency Inversion Principle)."""
        self.ffmpeg = ffmpeg
    
    def extract_frames_and_audio(
        self, 
        video_path: Path, 
        output_dir: Path, 
        fps: int = 1
    ) -> Tuple[Path, Path]:
        """
        Extract frames and audio from video.
        
        Args:
            video_path: Path to input video
            output_dir: Directory to save extracted data
            fps: Frames per second to extract
            
        Returns:
            Tuple of (frames_directory, audio_file_path)
        """
        logger.info(f"Extracting frames and audio from {video_path}")
        
        # Create subdirectories
        frames_dir = output_dir / "frames"
        audio_path = output_dir / "audio.wav"
        
        # Extract frames
        self.ffmpeg.extract_frames(video_path, frames_dir, fps)
        logger.info(f"Extracted frames to {frames_dir}")
        
        # Check if video has audio stream before extracting
        if self._has_audio_stream(video_path):
            # Extract audio
            self.ffmpeg.extract_audio(video_path, audio_path)
            logger.info(f"Extracted audio to {audio_path}")
        else:
            # Create silent audio file for videos without audio
            self._create_silent_audio(audio_path, video_path)
            logger.info(f"Created silent audio file at {audio_path}")
        
        return frames_dir, audio_path
    
    def get_video_info(self, video_path: Path) -> dict:
        """
        Get basic video information.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video metadata
        """
        try:
            # This would typically use ffprobe, but for simplicity we'll return basic info
            return {
                "path": str(video_path),
                "size": video_path.stat().st_size,
                "exists": video_path.exists()
            }
        except Exception as e:
            logger.error(f"Error getting video info: {e}")
            return {"error": str(e)}
    
    def _has_audio_stream(self, video_path: Path) -> bool:
        """
        Check if video has audio stream.
        
        Args:
            video_path: Path to video file
            
        Returns:
            True if video has audio stream, False otherwise
        """
        try:
            import subprocess
            import json
            
            # Use ffprobe to check for audio streams
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_streams",
                str(video_path)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                logger.warning(f"Could not check audio stream: {result.stderr}")
                return False
            
            data = json.loads(result.stdout)
            streams = data.get("streams", [])
            
            has_audio = any(
                stream.get("codec_type") == "audio" 
                for stream in streams
            )
            
            logger.info(f"Video has audio stream: {has_audio}")
            return has_audio
            
        except Exception as e:
            logger.warning(f"Error checking audio stream: {e}")
            return False
    
    def _create_silent_audio(self, audio_path: Path, video_path: Path) -> None:
        """
        Create silent audio file with same duration as video.
        
        Args:
            audio_path: Path to save silent audio file
            video_path: Path to original video file
        """
        try:
            import subprocess
            
            # Get video duration first
            duration = self._get_video_duration(video_path)
            if duration is None:
                duration = 10.0  # Default 10 seconds if can't get duration
            
            # Create silent audio with same duration
            cmd = [
                "ffmpeg",
                "-f", "lavfi",
                "-i", f"anullsrc=channel_layout=stereo:sample_rate=44100",
                "-t", str(duration),
                "-c:a", "pcm_s16le",
                str(audio_path)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                logger.error(f"Failed to create silent audio: {result.stderr}")
                raise RuntimeError("Failed to create silent audio")
            
            logger.info(f"Created silent audio file with duration {duration}s")
            
        except Exception as e:
            logger.error(f"Error creating silent audio: {e}")
            raise RuntimeError(f"Failed to create silent audio: {e}")
    
    def _get_video_duration(self, video_path: Path) -> float:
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
            
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                str(video_path)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return None
            
            data = json.loads(result.stdout)
            duration = float(data["format"]["duration"])
            return duration
            
        except Exception as e:
            logger.warning(f"Error getting video duration: {e}")
            return None
