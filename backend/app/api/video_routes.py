"""Video processing API routes."""
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Any

from app.repositories.video_repo import VideoRepository
from app.tasks import process_video_task, cut_video_task

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize repository (in production, this would be injected)
video_repo = VideoRepository()


class ProcessResponse(BaseModel):
    """Response model for video processing."""
    video_id: str
    start_second: float
    total_score: float
    duration: int
    scores: list[float]


class CutResponse(BaseModel):
    """Response model for video cutting."""
    video_id: str
    clip_url: str
    start_second: float
    duration: int
    file_size: int


@router.post("/upload")
async def upload_video(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Upload video file for processing.
    
    Args:
        file: Video file to upload
        
    Returns:
        Video upload information
    """
    logger.info(f"Uploading video: {file.filename}")
    
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('video/'):
            raise HTTPException(status_code=400, detail="File must be a video")
        
        # Check file size (max 100MB)
        content = await file.read()
        if len(content) > 100 * 1024 * 1024:  # 100MB
            raise HTTPException(status_code=400, detail="File too large. Maximum size is 100MB")
        
        # Validate file is not empty
        if len(content) == 0:
            raise HTTPException(status_code=400, detail="File is empty")
        
        # Save video
        result = video_repo.save_uploaded_video(content, file.filename)
        
        logger.info(f"Video uploaded successfully: {result['video_id']}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/process/{video_id}")
async def process_video(video_id: str) -> Dict[str, Any]:
    """
    Start background processing for video to find best hook segment.
    
    Args:
        video_id: Video identifier
        
    Returns:
        Task information for status tracking
    """
    logger.info(f"Starting background processing for video: {video_id}")
    
    try:
        # Start background task
        task = process_video_task.delay(video_id)
        
        return {
            "video_id": video_id,
            "task_id": task.id,
            "status": "processing",
            "message": "Video processing started in background"
        }
        
    except Exception as e:
        logger.error(f"Error starting processing: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start processing: {str(e)}")


@router.get("/download/{filename}")
async def download_clip(filename: str):
    """
    Download cut video clip.
    
    Args:
        filename: Clip filename
        
    Returns:
        Video file
    """
    from app.config import settings
    
    clip_path = settings.clips_dir / filename
    
    if not clip_path.exists():
        raise HTTPException(status_code=404, detail="Clip not found")
    
    return FileResponse(
        path=str(clip_path),
        filename=filename,
        media_type="video/mp4"
    )


@router.get("/status/{task_id}")
async def get_task_status(task_id: str) -> Dict[str, Any]:
    """
    Get status of background task.
    
    Args:
        task_id: Task identifier
        
    Returns:
        Task status and results
    """
    try:
        from app.celery_app import celery_app
        
        task = celery_app.AsyncResult(task_id)
        
        if task.state == "PENDING":
            response = {
                "task_id": task_id,
                "status": "pending",
                "message": "Task is waiting to be processed"
            }
        elif task.state == "PROGRESS":
            response = {
                "task_id": task_id,
                "status": "processing",
                "progress": task.info.get("progress", 0),
                "message": task.info.get("status", "Processing...")
            }
        elif task.state == "SUCCESS":
            response = {
                "task_id": task_id,
                "status": "completed",
                "result": task.result
            }
        elif task.state == "FAILURE":
            response = {
                "task_id": task_id,
                "status": "failed",
                "error": str(task.info)
            }
        else:
            response = {
                "task_id": task_id,
                "status": task.state,
                "message": "Unknown task state"
            }
        
        return response
        
    except Exception as e:
        logger.error(f"Error getting task status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get task status: {str(e)}")

@router.post("/cut/{video_id}")
async def cut_video(
    video_id: str,
    start_second: float = Query(..., description="Start time in seconds")
) -> Dict[str, Any]:
    """
    Start background cutting for video segment.
    
    Args:
        video_id: Video identifier
        start_second: Start time in seconds
        
    Returns:
        Task information for status tracking
    """
    logger.info(f"Starting background cutting for video: {video_id} at {start_second}s")
    
    try:
        # Start background task
        task = cut_video_task.delay(video_id, start_second)
        
        return {
            "video_id": video_id,
            "task_id": task.id,
            "status": "cutting",
            "message": "Video cutting started in background"
        }
        
    except Exception as e:
        logger.error(f"Error starting cutting: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start cutting: {str(e)}")

@router.delete("/cleanup/{video_id}")
async def cleanup_video(video_id: str) -> Dict[str, Any]:
    """
    Manually cleanup video files.
    
    Args:
        video_id: Video identifier
        
    Returns:
        Cleanup status
    """
    logger.info(f"Manual cleanup for video: {video_id}")
    
    success = video_repo.cleanup_video(video_id)
    
    if success:
        return {"message": f"Cleanup completed for video {video_id}"}
    else:
        raise HTTPException(status_code=500, detail="Cleanup failed")
