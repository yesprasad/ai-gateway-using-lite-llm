'''
this function creates the payload and invokes lite llm api that inturn makes calls to available models from the config
'''

from httpx import AsyncClient, ConnectError
from fastapi import HTTPException
from app.core.config import settings


async def call_model(prompt: str) -> str:
    try:
        payload = {
            "model": settings.model_alias,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 512,
        }
        async with AsyncClient() as client:
            response = await client.post(
                settings.litellm_proxy_base + "/v1/chat/completions",
                json=payload,
                timeout=60.0,
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
    except ConnectError:
        raise HTTPException