import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModel
import logging
import requests
import os

logger = logging.getLogger(__name__)

class TextClassifier(nn.Module):
    def __init__(self):
        super(TextClassifier, self).__init__()
        self.text_model = AutoModel.from_pretrained("xlm-roberta-base")
        self.dropout = nn.Dropout(0.3)
        self.classifier = nn.Linear(768, 2)

    def forward(self, input_ids, attention_mask):
        outputs = self.text_model(input_ids=input_ids, attention_mask=attention_mask)
        pooled = outputs.last_hidden_state[:, 0, :]
        pooled = self.dropout(pooled)
        return self.classifier(pooled)

class NewsClassifier:
    def __init__(self, model_path):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model_path = model_path
        self.tokenizer = None
        self.model = None
        
    def load(self):
        try:
            # Download model if not exists
            if not os.path.exists(self.model_path):
                logger.info(f"Model not found at {self.model_path}. Downloading...")
                url = os.environ.get('MODEL_URL')
                if not url:
                    raise ValueError("MODEL_URL environment variable not set")
                
                os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
                response = requests.get(url, stream=True)
                response.raise_for_status()
                
                with open(self.model_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                logger.info(f"Model downloaded successfully to {self.model_path}")
            
            logger.info(f"Loading model from {self.model_path}")
            
            self.tokenizer = AutoTokenizer.from_pretrained("xlm-roberta-base")
            self.model = TextClassifier()
            
            # Load with weights_only=False
            state_dict = torch.load(self.model_path, map_location=self.device, weights_only=False)
            
            # Filter out lm_head keys (not needed for classification)
            filtered_state_dict = {k: v for k, v in state_dict.items() if not k.startswith('lm_head.')}
            
            # Load only matching keys
            self.model.load_state_dict(filtered_state_dict, strict=False)
            
            self.model.to(self.device)
            self.model.eval()
            
            logger.info(f"Model loaded successfully on {self.device}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def predict(self, text):
        if not self.model or not self.tokenizer:
            raise ValueError("Model not loaded")
        
        inputs = self.tokenizer(
            text,
            max_length=128,
            padding='max_length',
            truncation=True,
            return_tensors="pt"
        )
        
        input_ids = inputs['input_ids'].to(self.device)
        attention_mask = inputs['attention_mask'].to(self.device)
        
        with torch.no_grad():
            outputs = self.model(input_ids, attention_mask)
            probs = torch.softmax(outputs, dim=1)
            confidence, pred = torch.max(probs, dim=1)
        
        label_map = {0: 'REAL', 1: 'FAKE'}
        prediction = label_map[pred.item()]
        
        probs_np = probs.cpu().numpy()[0]
        confidence_score = confidence.item() * 100
        
        real_prob = probs_np[0] * 100
        fake_prob = probs_np[1] * 100
        
        return prediction, confidence_score, [fake_prob, real_prob]
