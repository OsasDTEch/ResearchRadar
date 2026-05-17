# services/ollama.py

import os
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from dotenv import load_dotenv

load_dotenv()


def get_model() -> OpenAIChatModel:
    provider = OpenAIProvider(
        base_url=os.getenv("OLLAMA_BASE_URL"),
        api_key=os.getenv("OLLAMA_API_KEY"),
    )
    return OpenAIChatModel(
        model_name=os.getenv("OLLAMA_MODEL"),
        provider=provider,
    )