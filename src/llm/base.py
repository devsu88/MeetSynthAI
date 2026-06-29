from abc import ABC, abstractmethod
from typing import Any

class LLMProvider(ABC):
    @abstractmethod
    def get_model(self, model_name: str = "", temperature: float = 0.0) -> Any:
        """Return the instantiated LLM model for LangChain."""
        pass
