"""Audio analysis service for loudness and RMS calculation (Single Responsibility Principle)."""
import logging
from pathlib import Path
from typing import List
import librosa
import numpy as np

logger = logging.getLogger(__name__)


class AudioAnalyzer:
    """Analyzes audio characteristics for hook detection (Single Responsibility Principle)."""
    
    def __init__(self, sample_rate: int = 44100):
        """Initialize audio analyzer."""
        self.sample_rate = sample_rate
    
    def analyze_audio(self, audio_path: Path) -> List[float]:
        """
        Analyze audio file and return loudness scores per second.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of loudness scores per second
        """
        logger.info(f"Analyzing audio file {audio_path}")
        
        try:
            # Check if audio file exists and is not empty
            if not audio_path.exists() or audio_path.stat().st_size == 0:
                logger.warning(f"Audio file {audio_path} does not exist or is empty")
                return []
            
            # Load audio file
            y, sr = librosa.load(str(audio_path), sr=self.sample_rate)
            logger.info(f"Loaded audio: {len(y)} samples at {sr} Hz")
            
            # Check if audio is silent (all zeros)
            if np.all(y == 0):
                logger.info("Audio file is silent, returning zero scores")
                # Return zero scores for silent audio
                duration = len(y) / sr
                return [0.0] * int(duration)
            
            # Calculate RMS energy per second
            frame_length = sr  # 1 second frames
            hop_length = sr    # 1 second hop
            
            rms = librosa.feature.rms(
                y=y, 
                frame_length=frame_length, 
                hop_length=hop_length
            )[0]
            
            # Convert to dB scale for better normalization
            rms_db = librosa.power_to_db(rms**2, ref=np.max)
            
            # Normalize to 0-1 range
            rms_normalized = self._normalize_scores(rms_db)
            
            logger.info(f"Audio analysis complete. Found {len(rms_normalized)} second scores")
            return rms_normalized.tolist()
            
        except Exception as e:
            logger.error(f"Error analyzing audio {audio_path}: {e}")
            # Return empty list for failed audio analysis
            return []
    
    def _normalize_scores(self, scores: np.ndarray) -> np.ndarray:
        """
        Normalize scores to 0-1 range.
        
        Args:
            scores: Array of scores to normalize
            
        Returns:
            Normalized scores
        """
        if len(scores) == 0:
            return scores
        
        min_score = np.min(scores)
        max_score = np.max(scores)
        
        if max_score == min_score:
            return np.ones_like(scores) * 0.5
        
        normalized = (scores - min_score) / (max_score - min_score)
        return normalized
    
    def calculate_spectral_centroid(self, audio_path: Path) -> List[float]:
        """
        Calculate spectral centroid per second (optional feature).
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of spectral centroid values per second
        """
        try:
            y, sr = librosa.load(str(audio_path), sr=self.sample_rate)
            
            # Calculate spectral centroid
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            
            # Normalize
            normalized = self._normalize_scores(spectral_centroids)
            
            return normalized.tolist()
            
        except Exception as e:
            logger.error(f"Error calculating spectral centroid: {e}")
            return []
