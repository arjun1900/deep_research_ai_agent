"""
Configuration management for Deep Research AI Agent
"""
import os
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Central configuration class"""
    
    # API Keys
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # Azure OpenAI Configuration
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
    
    # Google Vertex AI Configuration
    GOOGLE_PROJECT_ID = os.getenv("GOOGLE_PROJECT_ID")
    GOOGLE_LOCATION = os.getenv("GOOGLE_LOCATION", "us-central1")
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    # SerperDev API for Web Search
    SERPER_API_KEY = os.getenv("SERPER_API_KEY")
    
    # Model Configuration
    CLAUDE_MODEL = "claude-sonnet-4-20250514"
    GPT_MODEL = "cira-mutiagent-demo"
    GEMINI_MODEL = "gemini-2.0-flash-exp"
    
    # Search Configuration
    MAX_SEARCH_ITERATIONS = 10
    MAX_RESULTS_PER_SEARCH = 10
    SEARCH_TIMEOUT = 30
    
    # Rate Limiting
    RATE_LIMIT_CALLS = 50
    RATE_LIMIT_PERIOD = 60  # seconds
    
    # Confidence Scoring
    MIN_CONFIDENCE_THRESHOLD = 0.6
    HIGH_CONFIDENCE_THRESHOLD = 0.85
    
    # Risk Assessment
    RISK_LEVELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    RISK_KEYWORDS = [
        "fraud", "lawsuit", "criminal", "investigation", "scandal",
        "bankruptcy", "sanction", "convicted", "indicted", "corruption"
    ]
    
    # Output Configuration
    OUTPUT_DIR = "outputs"
    REPORTS_DIR = f"{OUTPUT_DIR}/reports"
    LOGS_DIR = f"{OUTPUT_DIR}/logs"
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that required API keys are present"""
        # Check Anthropic
        if not cls.ANTHROPIC_API_KEY:
            print("Warning: ANTHROPIC_API_KEY not set")
            return False
        
        # Check Azure OpenAI
        if not cls.AZURE_OPENAI_API_KEY or not cls.AZURE_OPENAI_ENDPOINT:
            print("Warning: Azure OpenAI credentials not set")
            return False
        
        # Check Google Vertex AI
        if not cls.GOOGLE_PROJECT_ID:
            print("Warning: GOOGLE_PROJECT_ID not set")
            return False
        
        # Check SerperDev
        if not cls.SERPER_API_KEY:
            print("Warning: SERPER_API_KEY not set")
            return False
        
        return True
    
    @classmethod
    def get_model_config(cls, model_name: str) -> Dict[str, Any]:
        """Get configuration for specific model"""
        configs = {
            "claude": {
                "model": cls.CLAUDE_MODEL,
                "temperature": 0.0,
                "max_tokens": 4096
            },
            "gpt": {
                "model": cls.GPT_MODEL,
                "temperature": 0.0,
                "max_tokens": 4096
            },
            "gemini": {
                "model": cls.GEMINI_MODEL,
                "temperature": 0.0,
                "max_tokens": 4096
            }
        }
        return configs.get(model_name, {})