"""Video repository for dependency injection (Dependency Inversion Principle)."""
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import uuid
import shutil

from app.services.video_extractor import VideoExtractor
from app.services.motion_analyzer import MotionAnalyzer
from app.services.audio_analyzer import AudioAnalyzer
from app.services.optional_analyzer import ClipSimilarityAnalyzer, FaceEmotionAnalyzer
from app.services.scorer import ScoreAggregator, WindowSelector
from app.services.cutter import VideoCutter
from app.utils.ffmpeg_wrapper import FFmpegWrapper
from app.config import settings

logger = logging.getLogger(__name__)


class VideoRepository:
    """Repository for video processing operations (Dependency Inversion Principle)."""
    
    def __init__(self):
        """Initialize with all required services."""
        # Create FFmpeg wrapper
        self.ffmpeg = FFmpegWrapper()
        
        # Initialize all services with dependencies
        self.extractor = VideoExtractor(self.ffmpeg)
        self.motion_analyzer = MotionAnalyzer()
        self.audio_analyzer = AudioAnalyzer()
        self.cutter = VideoCutter(self.ffmpeg)
        
        # Optional analyzers
        self.clip_analyzer = ClipSimilarityAnalyzer() if settings.enable_clip_analysis else None
        self.emotion_analyzer = FaceEmotionAnalyzer() if settings.enable_emotion_analysis else None
        
        # Scoring components
        self.scorer = ScoreAggregator()
        self.window_selector = WindowSelector()
    
    def save_uploaded_video(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        Save uploaded video file.
        
        Args:
            file_content: Video file content
            filename: Original filename
            
        Returns:
            Dictionary with video info
        """
        video_id = str(uuid.uuid4())
        video_path = settings.upload_dir / f"{video_id}_{filename}"
        
        try:
            # Save file
            with open(video_path, 'wb') as f:
                f.write(file_content)
            
            logger.info(f"Video saved: {video_path}")
            
            return {
                "video_id": video_id,
                "path": str(video_path),
                "filename": filename,
                "size": len(file_content)
            }
            
        except Exception as e:
            logger.error(f"Error saving video: {e}")
            raise RuntimeError(f"Failed to save video: {e}")
    
    def process_video(self, video_id: str) -> Dict[str, Any]:
        """
        Process video to find best hook segment.
        
        Args:
            video_id: Video identifier
            
        Returns:
            Dictionary with processing results
        """
        logger.info(f"Processing video: {video_id}")
        
        try:
            # Find video file
            video_files = list(settings.upload_dir.glob(f"{video_id}_*"))
            if not video_files:
                raise FileNotFoundError(f"Video {video_id} not found")
            
            video_path = video_files[0]
            
            # Validate video file with FFmpeg first
            if not self._validate_video_file(video_path):
                raise ValueError("Invalid or corrupted video file")
            
            # Create processing directory
            process_dir = settings.output_dir / video_id
            process_dir.mkdir(parents=True, exist_ok=True)
            
            # Extract frames and audio
            frames_dir, audio_path = self.extractor.extract_frames_and_audio(
                video_path, process_dir
            )
            
            # Analyze motion
            motion_scores = self.motion_analyzer.analyze_frames(frames_dir)
            motion_per_second = self.motion_analyzer.calculate_motion_per_second(motion_scores)
            
            # Analyze audio
            audio_scores = self.audio_analyzer.analyze_audio(audio_path)
            
            # Optional analyses
            clip_scores = None
            emotion_scores = None
            
            if self.clip_analyzer:
                clip_scores = self.clip_analyzer.analyze(frames_dir)
            
            if self.emotion_analyzer:
                emotion_scores = self.emotion_analyzer.analyze(frames_dir)
            
            # Aggregate scores
            final_scores = self.scorer.aggregate_scores(
                motion_per_second,
                audio_scores,
                clip_scores,
                emotion_scores
            )
            
            # Find best window
            start_second, total_score = self.window_selector.find_best_window(final_scores)
            
            logger.info(f"Processing complete: start={start_second}s, score={total_score:.4f}")
            
            return {
                "video_id": video_id,
                "start_second": start_second,
                "total_score": total_score,
                "duration": settings.window_duration,
                "scores": final_scores
            }
            
        except Exception as e:
            logger.error(f"Error processing video {video_id}: {e}")
            raise RuntimeError(f"Video processing failed: {e}")
    
    def cut_video_segment(self, video_id: str, start_second: float) -> Dict[str, Any]:
        """
        Cut video segment from start time.
        
        Args:
            video_id: Video identifier
            start_second: Start time in seconds
            
        Returns:
            Dictionary with cut video info
        """
        logger.info(f"Cutting video segment: {video_id} at {start_second}s")
        
        try:
            # Find video file
            video_files = list(settings.upload_dir.glob(f"{video_id}_*"))
            if not video_files:
                raise FileNotFoundError(f"Video {video_id} not found")
            
            video_path = video_files[0]
            
            # Create output path
            clip_filename = f"{video_id}_clip_{start_second:.1f}s.mp4"
            clip_path = settings.clips_dir / clip_filename
            
            # Cut video
            self.cutter.cut_video(video_path, clip_path, start_second)
            
            # Get file info
            file_size = clip_path.stat().st_size
            
            logger.info(f"Video segment cut: {clip_path}")
            
            return {
                "video_id": video_id,
                "clip_path": str(clip_path),
                "clip_filename": clip_filename,
                "start_second": start_second,
                "duration": settings.window_duration,
                "file_size": file_size
            }
            
        except Exception as e:
            logger.error(f"Error cutting video segment: {e}")
            raise RuntimeError(f"Video cutting failed: {e}")
    
    def cleanup_video(self, video_id: str) -> bool:
        """
        Clean up video files and processing data.
        
        Args:
            video_id: Video identifier
            
        Returns:
            True if cleanup successful
        """
        try:
            # Remove uploaded video
            video_files = list(settings.upload_dir.glob(f"{video_id}_*"))
            for video_file in video_files:
                video_file.unlink()
            
            # Remove processing directory
            process_dir = settings.output_dir / video_id
            if process_dir.exists():
                shutil.rmtree(process_dir)
            
            # Remove clips
            clip_files = list(settings.clips_dir.glob(f"{video_id}_*"))
            for clip_file in clip_files:
                clip_file.unlink()
            
            logger.info(f"Cleanup complete for video: {video_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
            return False
    
    def _validate_video_file(self, video_path: Path) -> bool:
        """
        Validate video file using FFmpeg.
        
        Args:
            video_path: Path to video file
            
        Returns:
            True if video is valid, False otherwise
        """
        try:
            import subprocess
            
            # Use ffprobe to check if video is valid
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                str(video_path)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30  # 30 second timeout
            )
            
            if result.returncode != 0:
                logger.error(f"Video validation failed: {result.stderr}")
                return False
            
            # Check if video has video stream
            import json
            data = json.loads(result.stdout)
            has_video_stream = any(
                stream.get("codec_type") == "video" 
                for stream in data.get("streams", [])
            )
            
            if not has_video_stream:
                logger.error("No video stream found in file")
                return False
            
            logger.info(f"Video file validated successfully: {video_path}")
            return True
            
        except subprocess.TimeoutExpired:
            logger.error("Video validation timed out")
            return False
        except Exception as e:
            logger.error(f"Error validating video file: {e}")
            return False
