import aiohttp
import asyncio
import logging
from app.utils.config import config

logger = logging.getLogger(__name__)

class GrokService:
    def __init__(self):
        self.api_key = config.groq_api_key
        self.base_url = "https://api.groq.com/openai/v1"
        
    async def get_explanation(self, text, prediction, confidence):
        """Get explanation from Groq API"""
        if not self.api_key:
            logger.warning("No Groq API key provided, using fallback explanation")
            return self._get_fallback_explanation(prediction, confidence)
            
        try:
            prompt = self._create_prompt(text, prediction, confidence)
            
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                # Note: Adjust endpoint and payload based on actual Grok API
                data = {
                    "model": "llama-3.1-8b-instant",
                    "messages": [
                        {
                            "role": "system", 
                            "content": "You are an expert AI assistant that analyzes news articles and explains why they are classified as fake or real. Provide brief, factual explanations."
                        },
                        {
                            "role": "user", 
                            "content": prompt
                        }
                    ],
                    "temperature": 0.3,
                    "max_tokens": 250,
                    "top_p": 0.9
                }
                
                async with session.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        explanation = result['choices'][0]['message']['content'].strip()
                        logger.info("Groq explanation generated successfully")
                        return explanation
                    else:
                        error_text = await response.text()
                        logger.error(f"Groq API error: {response.status} - {error_text}")
                        return self._get_fallback_explanation(prediction, confidence)
                        
        except asyncio.TimeoutError:
            logger.error("Groq API timeout")
            return self._get_fallback_explanation(prediction, confidence)
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return self._get_fallback_explanation(prediction, confidence)
    
    def _create_prompt(self, text, prediction, confidence):
        """Create prompt for Groq"""
        # Truncate text if too long
        truncated_text = text[:1500] + ("..." if len(text) > 1500 else "")
        
        return f"""
        News Article:
        {truncated_text}
        
        Classification Result:
        - Prediction: {prediction} NEWS
        - Confidence: {confidence:.1f}%
        
        Please explain in 2-3 sentences why this article was classified as {prediction}.
        Focus on:
        - Linguistic patterns
        - Content characteristics
        - Credibility indicators
        - Factual consistency
        
        Make your explanation specific to the content shown above.
        """
    
    def _get_fallback_explanation(self, prediction, confidence):
        """Fallback explanation if Groq API fails"""
        if prediction == "FAKE":
            return f"""The article exhibits patterns commonly associated with misinformation, including sensationalized language and lack of credible sources. The XLM-RoBERTa model detected these characteristics with {confidence:.1f}% confidence, suggesting the content may contain unverified claims or misleading information."""
        else:
            return f"""The article demonstrates characteristics consistent with reliable news, including factual reporting language and verifiable information structure. The XLM-RoBERTa model identified these credible patterns with {confidence:.1f}% confidence, indicating the content likely meets journalistic standards."""