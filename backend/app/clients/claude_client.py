"""Anthropic Claude API client"""
from anthropic import AsyncAnthropic
from typing import Dict, Any
from app.clients.base import BaseLLMClient


class ClaudeClient(BaseLLMClient):
    """Client for Anthropic Claude API"""

    def __init__(self, api_key: str):
        self.client = AsyncAnthropic(api_key=api_key)

    async def generate(
        self,
        prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
        model: str = "claude-sonnet-4-20250514",
        **kwargs
    ) -> Dict[str, Any]:
        """Generate response from Claude API"""
        try:
            # Map our model names to Claude API model names
            model_mapping = {
                "claude-sonnet-4.5": "claude-sonnet-4-20250514",
                "claude-opus-4": "claude-opus-4-20250514"
            }
            api_model = model_mapping.get(model, model)

            message = await self.client.messages.create(
                model=api_model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract response
            response_text = ""
            if message.content:
                response_text = message.content[0].text

            # Calculate tokens used
            tokens_used = message.usage.input_tokens + message.usage.output_tokens

            return {
                "response": response_text,
                "tokens_used": tokens_used,
                "finish_reason": message.stop_reason or "stop"
            }

        except Exception as e:
            raise Exception(f"Claude API error: {str(e)}")

    async def health_check(self) -> bool:
        """Check if Claude API is available"""
        try:
            # Try a minimal API call
            await self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=10,
                messages=[{"role": "user", "content": "test"}]
            )
            return True
        except:
            return False
