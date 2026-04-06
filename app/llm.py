import os
import httpx
from typing import AsyncGenerator, Optional
import json

class LLMClient:
    """大模型调用客户端 - 支持多提供商"""
    
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "openai")
        self.api_key = os.getenv("LLM_API_KEY", "")
        self.model = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
        
        # 配置不同提供商
        self.config = {
            "openai": {
                "base_url": "https://api.openai.com/v1",
                "chat_endpoint": "/chat/completions"
            },
            "anthropic": {
                "base_url": "https://api.anthropic.com",
                "chat_endpoint": "/v1/messages"
            },
            "moonshot": {
                "base_url": "https://api.moonshot.cn/v1",
                "chat_endpoint": "/chat/completions"
            }
        }
    
    async def chat(self, messages: list, temperature: float = 0.7, max_tokens: int = 4000) -> str:
        """非流式对话"""
        async with httpx.AsyncClient() as client:
            if self.provider == "openai" or self.provider == "moonshot":
                response = await client.post(
                    f"{self.config[self.provider]['base_url']}{self.config[self.provider]['chat_endpoint']}",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "model": self.model,
                        "messages": messages,
                        "temperature": temperature,
                        "max_tokens": max_tokens
                    },
                    timeout=120.0
                )
                result = response.json()
                return result["choices"][0]["message"]["content"]
            
            elif self.provider == "anthropic":
                response = await client.post(
                    f"{self.config[self.provider]['base_url']}{self.config[self.provider]['chat_endpoint']}",
                    headers={
                        "x-api-key": self.api_key,
                        "anthropic-version": "2023-06-01"
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "temperature": temperature,
                        "max_tokens": max_tokens
                    },
                    timeout=120.0
                )
                result = response.json()
                return result["content"][0]["text"]
    
    async def chat_stream(self, messages: list, temperature: float = 0.7) -> AsyncGenerator[str, None]:
        """流式对话"""
        async with httpx.AsyncClient() as client:
            if self.provider == "openai" or self.provider == "moonshot":
                async with client.stream(
                    "POST",
                    f"{self.config[self.provider]['base_url']}{self.config[self.provider]['chat_endpoint']}",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "model": self.model,
                        "messages": messages,
                        "temperature": temperature,
                        "stream": True
                    },
                    timeout=120.0
                ) as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data = line[6:]
                            if data == "[DONE]":
                                break
                            try:
                                chunk = json.loads(data)
                                if chunk["choices"][0]["delta"].get("content"):
                                    yield chunk["choices"][0]["delta"]["content"]
                            except:
                                pass

# 全局LLM客户端
llm_client = LLMClient()
