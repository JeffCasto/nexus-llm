"""OpenAI API client"""
from openai import AsyncOpenAI
from typing import Dict, Any
from app.clients.base import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    """Client for OpenAI API"""

    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(api_key=api_key)

    async def generate(
        self,
        prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
        model: str = "gpt-4o",
        **kwargs
    ) -> Dict[str, Any]:
        """Generate response from OpenAI API"""
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )

            # Extract response
            response_text = response.choices[0].message.content or ""

            # Calculate tokens used
            tokens_used = response.usage.total_tokens

            return {
                "response": response_text,
                "tokens_used": tokens_used,
                "finish_reason": response.choices[0].finish_reason or "stop"
            }

        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")

    async def health_check(self) -> bool:
        """Check if OpenAI API is available"""
        try:
            # Try a minimal API call
            await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": "test"}],
                max_tokens=10
            )
            return True
        except:
            return False
