"""Score aggregation and normalization service (Single Responsibility Principle)."""
import logging
from typing import List, Dict, Optional
import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)


class ScoreAggregator:
    """Aggregates and normalizes scores from different analyzers (Single Responsibility Principle)."""
    
    def __init__(
        self,
        motion_weight: float = None,
        audio_weight: float = None,
        clip_weight: float = None,
        emotion_weight: float = None
    ):
        """Initialize with configurable weights (Open-Closed Principle)."""
        self.weights = {
            "motion": motion_weight or settings.motion_weight,
            "audio": audio_weight or settings.audio_weight,
            "clip": clip_weight or settings.clip_weight,
            "emotion": emotion_weight or settings.emotion_weight,
        }
        
        # Validate weights sum to 1.0
        total_weight = sum(self.weights.values())
        if abs(total_weight - 1.0) > 0.01:
            logger.warning(f"Weights sum to {total_weight}, normalizing to 1.0")
            self.weights = {k: v / total_weight for k, v in self.weights.items()}
    
    def normalize_scores(self, scores: List[float]) -> List[float]:
        """
        Normalize scores to 0-1 range.
        
        Args:
            scores: List of scores to normalize
            
        Returns:
            Normalized scores
        """
        if not scores:
            return []
        
        scores_array = np.array(scores)
        
        # Handle edge case where all scores are the same
        if np.std(scores_array) < 1e-9:
            return [0.5] * len(scores)
        
        # Min-max normalization with small epsilon to avoid division by zero
        min_score = np.min(scores_array)
        max_score = np.max(scores_array)
        
        normalized = (scores_array - min_score) / (max_score - min_score + 1e-9)
        return normalized.tolist()
    
    def aggregate_scores(
        self,
        motion_scores: List[float],
        audio_scores: List[float],
        clip_scores: Optional[List[float]] = None,
        emotion_scores: Optional[List[float]] = None
    ) -> List[float]:
        """
        Aggregate scores from different analyzers.
        
        Args:
            motion_scores: Motion analysis scores per second
            audio_scores: Audio analysis scores per second
            clip_scores: Optional CLIP similarity scores
            emotion_scores: Optional emotion analysis scores
            
        Returns:
            Aggregated scores per second
        """
        logger.info("Aggregating scores from analyzers")
        
        # Normalize all scores
        motion_norm = self.normalize_scores(motion_scores)
        audio_norm = self.normalize_scores(audio_scores)
        
        # Start with required scores
        final_scores = []
        min_length = min(len(motion_norm), len(audio_norm))
        
        for i in range(min_length):
            score = (
                self.weights["motion"] * motion_norm[i] +
                self.weights["audio"] * audio_norm[i]
            )
            final_scores.append(score)
        
        # Add optional scores if available
        if clip_scores and len(clip_scores) > 0:
            clip_norm = self.normalize_scores(clip_scores)
            for i in range(min(len(final_scores), len(clip_norm))):
                final_scores[i] += self.weights["clip"] * clip_norm[i]
        
        if emotion_scores and len(emotion_scores) > 0:
            emotion_norm = self.normalize_scores(emotion_scores)
            for i in range(min(len(final_scores), len(emotion_norm))):
                final_scores[i] += self.weights["emotion"] * emotion_norm[i]
        
        logger.info(f"Aggregated {len(final_scores)} final scores")
        return final_scores


class WindowSelector:
    """Selects best window for video cutting (Single Responsibility Principle)."""
    
    def __init__(self, window_duration: int = 8):
        """Initialize with window duration in seconds."""
        self.window_duration = window_duration
    
    def find_best_window(self, scores: List[float]) -> tuple[int, float]:
        """
        Find the best sliding window using dynamic programming.
        
        Args:
            scores: List of scores per second
            
        Returns:
            Tuple of (start_second, total_score)
        """
        if not scores or len(scores) < self.window_duration:
            logger.warning("Not enough scores for window selection")
            return 0, 0.0
        
        logger.info(f"Finding best {self.window_duration}-second window from {len(scores)} scores")
        
        # Calculate initial window sum
        best_start = 0
        best_total = sum(scores[:self.window_duration])
        current_total = best_total
        
        # Slide window and find maximum
        for i in range(1, len(scores) - self.window_duration + 1):
            # Remove leftmost element, add rightmost element
            current_total = current_total - scores[i-1] + scores[i + self.window_duration - 1]
            
            if current_total > best_total:
                best_total = current_total
                best_start = i
        
        logger.info(f"Best window: start={best_start}s, score={best_total:.4f}")
        return best_start, best_total
