"""Motion analysis service using optical flow (Single Responsibility Principle)."""
import logging
from pathlib import Path
from typing import List
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class MotionAnalyzer:
    """Analyzes motion in video frames using optical flow (Single Responsibility Principle)."""
    
    def __init__(self):
        """Initialize motion analyzer."""
        self.flow_params = {
            'pyr_scale': 0.5,
            'levels': 3,
            'winsize': 15,
            'iterations': 3,
            'poly_n': 5,
            'poly_sigma': 1.2,
            'flags': 0
        }
    
    def analyze_frames(self, frames_dir: Path) -> List[float]:
        """
        Analyze motion in extracted frames.
        
        Args:
            frames_dir: Directory containing extracted frames
            
        Returns:
            List of motion scores per second
        """
        logger.info(f"Analyzing motion in {frames_dir}")
        
        frame_files = sorted(frames_dir.glob("frame_*.jpg"))
        if not frame_files:
            logger.warning("No frames found for motion analysis")
            return []
        
        motion_scores = []
        prev_gray = None
        
        for i, frame_path in enumerate(frame_files):
            try:
                # Load frame
                frame = cv2.imread(str(frame_path))
                if frame is None:
                    logger.warning(f"Could not load frame {frame_path}")
                    continue
                
                # Convert to grayscale
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                if prev_gray is not None:
                    # Calculate optical flow
                    flow = cv2.calcOpticalFlowFarneback(
                        prev_gray, gray, None, **self.flow_params
                    )
                    
                    # Calculate motion magnitude
                    magnitude = np.sqrt(flow[..., 0]**2 + flow[..., 1]**2)
                    motion_score = np.mean(magnitude)
                    motion_scores.append(motion_score)
                    
                    logger.debug(f"Frame {i}: motion_score = {motion_score:.4f}")
                
                prev_gray = gray
                
            except Exception as e:
                logger.error(f"Error processing frame {frame_path}: {e}")
                continue
        
        logger.info(f"Motion analysis complete. Found {len(motion_scores)} motion scores")
        return motion_scores
    
    def calculate_motion_per_second(self, motion_scores: List[float], fps: int = 1) -> List[float]:
        """
        Aggregate motion scores per second.
        
        Args:
            motion_scores: List of motion scores per frame
            fps: Frames per second
            
        Returns:
            List of motion scores per second
        """
        if not motion_scores:
            return []
        
        # Group scores by second
        scores_per_second = []
        for i in range(0, len(motion_scores), fps):
            second_scores = motion_scores[i:i + fps]
            avg_score = np.mean(second_scores) if second_scores else 0.0
            scores_per_second.append(avg_score)
        
        logger.info(f"Aggregated {len(motion_scores)} frame scores into {len(scores_per_second)} second scores")
        return scores_per_second
