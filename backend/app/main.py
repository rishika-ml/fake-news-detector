from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.schemas.prediction import PredictionRequest, PredictionResponse
from app.services.model_service import ModelService
from app.services.grok_service import GrokService
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global service instances
model_service = None
grok_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load models at startup and cleanup at shutdown"""
    global model_service, grok_service
    
    logger.info("🚀 Starting Fake News Detection API...")
    
    # Initialize services
    model_service = ModelService()
    grok_service = GrokService()
    
    # Load model
    try:
        model_service.load_model()
        logger.info("✅ Model loaded successfully")
    except FileNotFoundError as e:
        logger.error(f"❌ {e}")
        logger.error("Please place your best_text_model.pth in backend/models/")
        raise
    except Exception as e:
        logger.error(f"❌ Failed to load model: {e}")
        raise
    
    yield
    
    # Cleanup
    logger.info("🔄 Shutting down...")

app = FastAPI(
    title="Fake News Detection API",
    description="AI-powered fake news detection using XLM-RoBERTa and Groq",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Fake News Detection API",
        "status": "running",
        "model": "XLM-RoBERTa Base",
        "endpoints": {
            "/": "API Info",
            "/api/predict": "POST - Predict news authenticity"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    global model_service
    return {
        "status": "healthy",
        "model_loaded": model_service.is_loaded if model_service else False
    }

@app.post("/api/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Predict if a news article is FAKE or REAL
    
    - **text**: The news article text to analyze
    """
    global model_service, grok_service
    
    if not model_service or not grok_service:
        raise HTTPException(status_code=503, detail="Services not initialized")
    
    if not model_service.is_loaded:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        logger.info(f"Processing prediction request (text length: {len(request.text)})")
        
        # Get prediction from model
        prediction, confidence, probabilities = model_service.predict(request.text)
        
        # Get explanation from Grok
        try:
            explanation = await grok_service.get_explanation(
                request.text,
                prediction,
                confidence
            )
        except Exception as e:
            logger.warning(f"Grok explanation failed: {e}")
            explanation = grok_service._get_fallback_explanation(prediction, confidence)
        
        response = PredictionResponse(
            prediction=prediction,
            confidence=confidence,
            real_probability=probabilities[1],  # REAL is index 1
            fake_probability=probabilities[0],  # FAKE is index 0
            explanation=explanation
        )
        
        logger.info(f"Prediction complete: {prediction} ({confidence:.2f}%)")
        return response
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")