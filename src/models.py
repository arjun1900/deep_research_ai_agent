"""
Multi-model integration for Deep Research AI Agent
Integrates Claude Opus, Azure OpenAI GPT-4, and Google Gemini via Vertex AI
"""
from typing import Dict, Any, Optional
from langchain_anthropic import ChatAnthropic
from langchain_openai import AzureChatOpenAI
from langchain_google_vertexai import ChatVertexAI
from langchain_core.messages import HumanMessage, SystemMessage
from src.config import Config
import logging
import os

logger = logging.getLogger(__name__)

class MultiModelOrchestrator:
    """Orchestrates multiple AI models for different research tasks"""
    
    def __init__(self):
        """Initialize all AI models"""
        self.claude = self._init_claude()
        self.gpt = self._init_azure_gpt()
        self.gemini = self._init_vertex_gemini()
        
        # Model specializations
        self.model_roles = {
            "claude": "deep_analysis",      # Best for complex reasoning
            "gpt": "fact_extraction",       # Best for structured data
            "gemini": "risk_assessment"     # Best for pattern recognition
        }
    
    def _init_claude(self) -> ChatAnthropic:
        """Initialize Claude model"""
        try:
            return ChatAnthropic(
                model=Config.CLAUDE_MODEL,
                anthropic_api_key=Config.ANTHROPIC_API_KEY,
                temperature=0.3,
                max_tokens=4096
            )
        except Exception as e:
            logger.error(f"Failed to initialize Claude: {e}")
            return None
    
    def _init_azure_gpt(self) -> AzureChatOpenAI:
        """Initialize Azure OpenAI GPT-4 model"""
        try:
            return AzureChatOpenAI(
                azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
                api_key=Config.AZURE_OPENAI_API_KEY,
                api_version=Config.AZURE_OPENAI_API_VERSION,
                deployment_name=Config.AZURE_OPENAI_DEPLOYMENT,
                temperature=0.3,
                max_tokens=4096
            )
        except Exception as e:
            logger.error(f"Failed to initialize Azure OpenAI: {e}")
            return None
    
    def _init_vertex_gemini(self) -> ChatVertexAI:
        """Initialize Google Gemini via Vertex AI"""
        try:
            # Set credentials if provided
            if Config.GOOGLE_APPLICATION_CREDENTIALS:
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = Config.GOOGLE_APPLICATION_CREDENTIALS
            
            return ChatVertexAI(
                model=Config.GEMINI_MODEL,
                project=Config.GOOGLE_PROJECT_ID,
                location=Config.GOOGLE_LOCATION,
                temperature=0.3,
                max_tokens=4096
            )
        except Exception as e:
            logger.error(f"Failed to initialize Vertex AI Gemini: {e}")
            return None
    
    def invoke_model(
        self,
        model_name: str,
        prompt: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """Invoke specific model with error handling"""
        try:
            model = getattr(self, model_name)
            if model is None:
                raise ValueError(f"Model {model_name} not initialized")
            
            messages = []
            if system_prompt:
                messages.append(SystemMessage(content=system_prompt))
            messages.append(HumanMessage(content=prompt))
            
            response = model.invoke(messages)
            return response.content
        
        except Exception as e:
            logger.error(f"Error invoking {model_name}: {e}")
            return f"Error: {str(e)}"
    
    # def analyze_with_claude(self, context: str, query: str) -> str:
    #     """Use Claude for deep analysis and reasoning"""
    #     system_prompt = """You are an expert research analyst specializing in deep investigations.
    #     Analyze the provided information carefully and provide comprehensive insights.
    #     Focus on connections, patterns, and implications that may not be immediately obvious."""
    #
    #     prompt = f"""Context:\n{context}\n\nQuery:\n{query}\n\nProvide a detailed analysis."""
    #
    #     return self.invoke_model("claude", prompt, system_prompt)
    
    # def extract_facts_with_gpt(self, text: str) -> Dict[str, Any]:
    #     """Use Azure OpenAI GPT-4.1 for structured fact extraction"""
    #     system_prompt = """You are a precise fact extraction system.
    #     Extract structured information from the provided text.
    #     Return facts in a clear, organized format with categories."""
    #
    #     prompt = f"""Extract all relevant facts from this text:\n\n{text}\n\n
    #     Organize facts into categories:
    #     - Personal Information
    #     - Professional History
    #     - Financial Information
    #     - Associations & Connections
    #     - Timeline Events
    #     - Other Notable Facts"""
    #
    #     return self.invoke_model("gpt", prompt, system_prompt)
    
    # def assess_risk_with_gemini(self, information: str) -> Dict[str, Any]:
    #     """Use Vertex AI Gemini for risk pattern recognition"""
    #     system_prompt = """You are a risk assessment specialist.
    #     Analyze the provided information for potential red flags, inconsistencies,
    #     or concerning patterns. Provide a risk level and detailed justification."""
    #
    #     prompt = f"""Analyze this information for risks:\n\n{information}\n\n
    #     Provide:
    #     1. Risk Level (LOW, MEDIUM, HIGH, CRITICAL)
    #     2. Key Risk Factors
    #     3. Red Flags Identified
    #     4. Recommendations"""
    #
    #     return self.invoke_model("gemini", prompt, system_prompt)
    
    # def consensus_analysis(self, query: str, context: str) -> str:
    #     """Get consensus from all models for critical decisions"""
    #     results = {
    #         "claude": self.analyze_with_claude(context, query),
    #         "gpt": self.extract_facts_with_gpt(context),
    #         "gemini": self.assess_risk_with_gemini(context)
    #     }
    #
    #     # Synthesize results
    #     synthesis_prompt = f"""Synthesize these analyses into a comprehensive conclusion:
    #
    #     Claude Analysis: {results['claude']}
    #
    #     Azure GPT-4 Facts: {results['gpt']}
    #
    #     Vertex Gemini Risk Assessment: {results['gemini']}
    #
    #     Provide a unified, actionable conclusion."""
    #
    #     return self.invoke_model("claude", synthesis_prompt)
    #
    # def get_model_for_task(self, task_type: str):
    #     """Get the best model for specific task type"""
    #     task_model_map = {
    #         "analysis": self.claude,
    #         "extraction": self.gpt,
    #         "risk": self.gemini,
    #         "synthesis": self.claude
    #     }
    #     return task_model_map.get(task_type, self.claude)