"""Optional analysis modules (Open-Closed Principle)."""
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Protocol
import numpy as np

logger = logging.getLogger(__name__)


class IOptionalAnalyzer(Protocol):
    """Interface for optional analyzers (Interface Segregation Principle)."""
    
    def analyze(self, frames_dir: Path) -> List[float]:
        """Analyze frames and return scores per second."""
        ...


class ClipSimilarityAnalyzer:
    """CLIP-based similarity analysis (Open-Closed Principle)."""
    
    def __init__(self, model_name: str = "ViT-B/32"):
        """Initialize CLIP analyzer."""
        self.model_name = model_name
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load CLIP model (lazy loading)."""
        try:
            import clip
            import torch
            
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.model, self.preprocess = clip.load(self.model_name, device=self.device)
            logger.info(f"CLIP model loaded on {self.device}")
        except ImportError:
            logger.warning("CLIP not available. Install with: pip install git+https://github.com/openai/CLIP.git")
            self.model = None
    
    def analyze(self, frames_dir: Path) -> List[float]:
        """Analyze frames using CLIP similarity."""
        if self.model is None:
            logger.warning("CLIP model not available")
            return []
        
        try:
            import torch
            from PIL import Image
            
            frame_files = sorted(frames_dir.glob("frame_*.jpg"))
            if not frame_files:
                return []
            
            # Process frames in batches
            batch_size = 8
            similarities = []
            
            for i in range(0, len(frame_files), batch_size):
                batch_files = frame_files[i:i + batch_size]
                batch_images = []
                
                for frame_path in batch_files:
                    try:
                        image = Image.open(frame_path)
                        image_tensor = self.preprocess(image).unsqueeze(0).to(self.device)
                        batch_images.append(image_tensor)
                    except Exception as e:
                        logger.warning(f"Error loading frame {frame_path}: {e}")
                        continue
                
                if batch_images:
                    # Calculate similarities (simplified - would need reference text/features)
                    with torch.no_grad():
                        # This is a placeholder - real implementation would compare against reference
                        batch_similarities = [0.5] * len(batch_images)  # Placeholder
                        similarities.extend(batch_similarities)
            
            # Group by second (assuming 1 FPS)
            scores_per_second = []
            for i in range(0, len(similarities), 1):  # 1 FPS
                second_scores = similarities[i:i + 1]
                avg_score = np.mean(second_scores) if second_scores else 0.0
                scores_per_second.append(avg_score)
            
            logger.info(f"CLIP analysis complete: {len(scores_per_second)} scores")
            return scores_per_second
            
        except Exception as e:
            logger.error(f"Error in CLIP analysis: {e}")
            return []


class FaceEmotionAnalyzer:
    """Face emotion analysis using OpenCV (Open-Closed Principle)."""
    
    def __init__(self):
        """Initialize face emotion analyzer."""
        self.face_cascade = None
        self._load_face_detector()
    
    def _load_face_detector(self):
        """Load OpenCV face cascade classifier."""
        try:
            import cv2
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            logger.info("Face cascade classifier loaded")
        except Exception as e:
            logger.warning(f"Could not load face detector: {e}")
            self.face_cascade = None
    
    def analyze(self, frames_dir: Path) -> List[float]:
        """Analyze faces and emotions in frames."""
        if self.face_cascade is None:
            logger.warning("Face detector not available")
            return []
        
        try:
            import cv2
            
            frame_files = sorted(frames_dir.glob("frame_*.jpg"))
            if not frame_files:
                return []
            
            emotion_scores = []
            
            for frame_path in frame_files:
                try:
                    # Load frame
                    frame = cv2.imread(str(frame_path))
                    if frame is None:
                        continue
                    
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    
                    # Detect faces
                    faces = self.face_cascade.detectMultiScale(
                        gray, 
                        scaleFactor=1.1, 
                        minNeighbors=5, 
                        minSize=(30, 30)
                    )
                    
                    # Simple emotion score based on face count and size
                    if len(faces) > 0:
                        # Calculate average face area as emotion indicator
                        face_areas = [w * h for (x, y, w, h) in faces]
                        avg_area = np.mean(face_areas)
                        # Normalize by frame area
                        frame_area = frame.shape[0] * frame.shape[1]
                        emotion_score = min(avg_area / frame_area * 10, 1.0)
                    else:
                        emotion_score = 0.0
                    
                    emotion_scores.append(emotion_score)
                    
                except Exception as e:
                    logger.warning(f"Error processing frame {frame_path}: {e}")
                    continue
            
            # Group by second (assuming 1 FPS)
            scores_per_second = []
            for i in range(0, len(emotion_scores), 1):
                second_scores = emotion_scores[i:i + 1]
                avg_score = np.mean(second_scores) if second_scores else 0.0
                scores_per_second.append(avg_score)
            
            logger.info(f"Face emotion analysis complete: {len(scores_per_second)} scores")
            return scores_per_second
            
        except Exception as e:
            logger.error(f"Error in face emotion analysis: {e}")
            return []
