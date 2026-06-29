from langchain_openai import ChatOpenAI
from .base import LLMProvider
from ..config.settings import settings

class OpenAIProvider(LLMProvider):
    def get_model(self, model_name: str = "", temperature: float = -1.0) -> ChatOpenAI:
        name = model_name if model_name else settings.OPENAI_MODEL
        temp = temperature if temperature >= 0.0 else settings.TEMPERATURE
        
        return ChatOpenAI(
            model=name,
            temperature=temp,
            api_key=settings.OPENAI_API_KEY
        )
