"""Base LLM client interface"""
from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients"""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a response from the LLM

        Returns:
            Dict with keys:
                - response: str
                - tokens_used: int
                - finish_reason: str
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the LLM endpoint is available"""
        pass
