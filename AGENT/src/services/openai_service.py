from typing import Optional
from openai import OpenAI, AzureOpenAI
import os

class LLMService:
    """Base LLM service interface"""
    
    def generate(self, prompt: str, **kwargs) -> str:
        raise NotImplementedError

class OpenAIService(LLMService):
    """OpenAI LLM service"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
    
    def generate(self, prompt: str, **kwargs) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=kwargs.get("temperature", 0.7),
            max_tokens=kwargs.get("max_tokens", 1000)
        )
        return response.choices[0].message.content

class AzureOpenAIService(LLMService):
    """Azure OpenAI service"""
    
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
        )
        self.deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
    
    def generate(self, prompt: str, **kwargs) -> str:
        response = self.client.chat.completions.create(
            model=self.deployment,
            messages=[{"role": "user", "content": prompt}],
            temperature=kwargs.get("temperature", 0.7),
            max_tokens=kwargs.get("max_tokens", 1000)
        )
        return response.choices[0].message.content

class LLMServiceFactory:
    """Factory to create LLM services"""
    
    @staticmethod
    def create(service_type: str = "openai") -> LLMService:
        if service_type == "azure":
            return AzureOpenAIService()
        return OpenAIService()
