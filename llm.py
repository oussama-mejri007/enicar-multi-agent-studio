"""Shared model constructors: GPT for reasoning, local Ollama for bulk drafting."""

from __future__ import annotations

from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

import config


def get_reasoning_llm(provider: str = "Groq", temperature: float = 0.2) -> ChatOpenAI:
    """Planner / critic / writer model. All backends expose OpenAI-compatible APIs."""
    providers = {
        "Groq": ("GROQ_API_KEY", config.GROQ_API_KEY, config.GROQ_BASE_URL, config.GROQ_MODEL),
        "Agnes 2.5 Flash": ("AGNES_API_KEY", config.AGNES_API_KEY, config.AGNES_BASE_URL, config.AGNES_MODEL),
        "OpenAI GPT": ("OPENAI_API_KEY", config.OPENAI_API_KEY, config.OPENAI_BASE_URL, config.OPENAI_MODEL),
    }
    env_name, api_key, base_url, model = providers.get(provider, providers["OpenAI GPT"])
    if not api_key:
        raise RuntimeError(
            f"{env_name} is not set. Export it or add it to a .env file (see .env.example)."
        )
    return ChatOpenAI(
        model=model,
        base_url=base_url,
        api_key=api_key,
        temperature=temperature,
        timeout=config.REASONING_TIMEOUT_SECONDS,
    )


def get_local(model_name: str, temperature: float = 0.3) -> ChatOllama:
    """Researcher model: cheap local summarization/drafting via Ollama.

    A stuck or overloaded local model must not hang the whole research run,
    so requests are bounded and the caller (researcher_node) falls back to
    the raw snippet on any failure, including a timeout.
    """
    return ChatOllama(
        model=model_name,
        base_url=config.OLLAMA_BASE_URL,
        temperature=temperature,
        client_kwargs={"timeout": config.OLLAMA_TIMEOUT_SECONDS},
    )
