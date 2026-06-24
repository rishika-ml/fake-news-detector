from pydantic import BaseModel, Field, validator

class PredictionRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    
    @validator('text')
    def validate_text(cls, v):
        if not v or not v.strip():
            raise ValueError('Text cannot be empty')
        return v.strip()
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "Breaking news: Scientists discover revolutionary cure for cancer..."
            }
        }

class PredictionResponse(BaseModel):
    prediction: str  # "REAL" or "FAKE"
    confidence: float  # Confidence percentage
    real_probability: float  # Probability of being REAL
    fake_probability: float  # Probability of being FAKE
    explanation: str  # AI explanation from Grok
    
    class Config:
        json_schema_extra = {
            "example": {
                "prediction": "FAKE",
                "confidence": 97.4,
                "real_probability": 2.6,
                "fake_probability": 97.4,
                "explanation": "Based on linguistic patterns and content analysis..."
            }
        }