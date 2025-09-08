"""Celery tasks for background video processing."""
import logging
from celery import current_task
from app.repositories.video_repo import VideoRepository
from app.config import settings
from app.celery_app import celery_app

logger = logging.getLogger(__name__)

# Initialize repository
video_repo = VideoRepository()

@celery_app.task(bind=True)
def process_video_task(self, video_id: str):
    """
    Background task to process video and find best hook segment.
    
    Args:
        video_id: Video identifier
        
    Returns:
        Dictionary with processing results
    """
    try:
        # Update task state
        self.update_state(
            state="PROGRESS",
            meta={"status": "Starting video processing", "progress": 0}
        )
        
        logger.info(f"Starting background processing for video: {video_id}")
        
        # Find video file
        video_files = list(settings.upload_dir.glob(f"{video_id}_*"))
        if not video_files:
            raise FileNotFoundError(f"Video {video_id} not found")
        
        video_path = video_files[0]
        
        # Validate video file
        self.update_state(
            state="PROGRESS",
            meta={"status": "Validating video file", "progress": 10}
        )
        
        if not video_repo._validate_video_file(video_path):
            raise ValueError("Invalid or corrupted video file")
        
        # Create processing directory
        process_dir = settings.output_dir / video_id
        process_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract frames and audio
        self.update_state(
            state="PROGRESS",
            meta={"status": "Extracting frames and audio", "progress": 20}
        )
        
        frames_dir, audio_path = video_repo.extractor.extract_frames_and_audio(
            video_path, process_dir
        )
        
        # Analyze motion
        self.update_state(
            state="PROGRESS",
            meta={"status": "Analyzing motion", "progress": 40}
        )
        
        motion_scores = video_repo.motion_analyzer.analyze_frames(frames_dir)
        motion_per_second = video_repo.motion_analyzer.calculate_motion_per_second(motion_scores)
        
        # Analyze audio
        self.update_state(
            state="PROGRESS",
            meta={"status": "Analyzing audio", "progress": 60}
        )
        
        audio_scores = video_repo.audio_analyzer.analyze_audio(audio_path)
        
        # Optional analyses
        clip_scores = None
        emotion_scores = None
        
        if video_repo.clip_analyzer:
            self.update_state(
                state="PROGRESS",
                meta={"status": "CLIP analysis", "progress": 70}
            )
            clip_scores = video_repo.clip_analyzer.analyze(frames_dir)
        
        if video_repo.emotion_analyzer:
            self.update_state(
                state="PROGRESS",
                meta={"status": "Emotion analysis", "progress": 80}
            )
            emotion_scores = video_repo.emotion_analyzer.analyze(frames_dir)
        
        # Aggregate scores
        self.update_state(
            state="PROGRESS",
            meta={"status": "Calculating final scores", "progress": 90}
        )
        
        final_scores = video_repo.scorer.aggregate_scores(
            motion_per_second,
            audio_scores,
            clip_scores,
            emotion_scores
        )
        
        # Find best window
        start_second, total_score = video_repo.window_selector.find_best_window(final_scores)
        
        # Complete processing
        result = {
            "video_id": video_id,
            "start_second": start_second,
            "total_score": total_score,
            "duration": settings.window_duration,
            "scores": final_scores,
            "status": "completed"
        }
        
        self.update_state(
            state="SUCCESS",
            meta=result
        )
        
        logger.info(f"Background processing completed for video: {video_id}")
        return result
        
    except Exception as e:
        logger.error(f"Error in background processing for video {video_id}: {e}")
        
        # Update task state with error
        self.update_state(
            state="FAILURE",
            meta={
                "error": str(e),
                "status": "failed"
            }
        )
        
        raise e

@celery_app.task(bind=True)
def cut_video_task(self, video_id: str, start_second: float):
    """
    Background task to cut video segment.
    
    Args:
        video_id: Video identifier
        start_second: Start time in seconds
        
    Returns:
        Dictionary with cut video info
    """
    try:
        self.update_state(
            state="PROGRESS",
            meta={"status": "Cutting video segment", "progress": 0}
        )
        
        logger.info(f"Starting video cutting for video: {video_id} at {start_second}s")
        
        result = video_repo.cut_video_segment(video_id, start_second)
        
        self.update_state(
            state="SUCCESS",
            meta={
                **result,
                "status": "completed"
            }
        )
        
        logger.info(f"Video cutting completed for video: {video_id}")
        return result
        
    except Exception as e:
        logger.error(f"Error cutting video {video_id}: {e}")
        
        self.update_state(
            state="FAILURE",
            meta={
                "error": str(e),
                "status": "failed"
            }
        )
        
        raise e
