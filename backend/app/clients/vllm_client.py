"""vLLM client for local models"""
import httpx
from typing import Dict, Any
from app.clients.base import BaseLLMClient


class VLLMClient(BaseLLMClient):
    """Client for local vLLM server"""

    def __init__(self, endpoint: str):
        self.endpoint = endpoint.rstrip("/")
        self.client = httpx.AsyncClient(timeout=120.0)

    async def generate(
        self,
        prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
        model: str = "",
        **kwargs
    ) -> Dict[str, Any]:
        """Generate response from vLLM server"""
        try:
            payload = {
                "prompt": prompt,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stop": kwargs.get("stop", None)
            }

            # Add model name if provided
            if model:
                payload["model"] = model

            response = await self.client.post(
                f"{self.endpoint}/v1/completions",
                json=payload
            )
            response.raise_for_status()

            data = response.json()

            # Extract response from vLLM format
            if "choices" in data and len(data["choices"]) > 0:
                text = data["choices"][0]["text"]
                finish_reason = data["choices"][0].get("finish_reason", "stop")
            else:
                text = ""
                finish_reason = "error"

            # Extract token usage
            usage = data.get("usage", {})
            tokens_used = usage.get("total_tokens", 0)

            return {
                "response": text.strip(),
                "tokens_used": tokens_used,
                "finish_reason": finish_reason
            }

        except httpx.HTTPError as e:
            raise Exception(f"vLLM API error: {str(e)}")
        except Exception as e:
            raise Exception(f"vLLM client error: {str(e)}")

    async def health_check(self) -> bool:
        """Check if vLLM server is available"""
        try:
            response = await self.client.get(f"{self.endpoint}/health")
            return response.status_code == 200
        except:
            return False

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
