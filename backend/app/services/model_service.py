from app.models.news_classifier import NewsClassifier
from app.utils.config import config
import logging
import os

logger = logging.getLogger(__name__)

class ModelService:
    def __init__(self):
        self.model = None
        self.is_loaded = False
        
    def load_model(self):
        """Load the model once at startup"""
        try:
            model_path = config.model_path
            
            # Check if model exists
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Model file not found at {model_path}")
            
            logger.info(f"Loading model from {model_path}")
            
            classifier = NewsClassifier(model_path)
            classifier.load()
            
            self.model = classifier
            self.is_loaded = True
            logger.info("Model service initialized successfully")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
            
    def predict(self, text):
        """Predict using loaded model"""
        if not self.is_loaded:
            raise ValueError("Model not loaded")
        
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
            
        return self.model.predict(text)