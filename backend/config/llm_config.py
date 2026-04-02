"""
llm_config.py
--------------
Central LLM configuration factory.
Returns the right LangChain ChatModel based on .env settings.

Switch providers by changing LLM_PROVIDER in .env:
  - "groq"   → ChatGroq (free tier, fast, Llama 3.3 70B)
  - "openai"  → ChatOpenAI (GPT-4o-mini, GPT-4o)
  - "ollama"  → ChatOllama (local, offline dev)
"""

import os
from dotenv import load_dotenv

load_dotenv()


def get_llm(temperature: float = 0.3):
    """
    Returns a LangChain ChatModel based on LLM_PROVIDER env var.
    All agents call this — change .env, restart, every agent switches.
    """
    provider = os.getenv("LLM_PROVIDER", "groq").lower()

    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=temperature,
        )

    elif provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            api_key=os.getenv("OPENAI_API_KEY"),
            temperature=temperature,
        )

    elif provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "llama3:8b"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            temperature=temperature,
        )

    else:
        raise ValueError(
            f"Unknown LLM_PROVIDER: '{provider}'. "
            f"Valid options: 'groq', 'openai', 'ollama'"
        )


def get_provider_info() -> dict:
    """Returns current LLM provider info (for API status endpoints)."""
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    info = {"provider": provider}

    if provider == "groq":
        info["model"] = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        info["has_key"] = bool(os.getenv("GROQ_API_KEY"))
    elif provider == "openai":
        info["model"] = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        info["has_key"] = bool(os.getenv("OPENAI_API_KEY"))
    elif provider == "ollama":
        info["model"] = os.getenv("OLLAMA_MODEL", "llama3:8b")
        info["base_url"] = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    return info
