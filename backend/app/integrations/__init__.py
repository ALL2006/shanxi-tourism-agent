"""
第三方API集成模块
"""
from .llm_client import LLMClient, create_llm_client

__all__ = ["LLMClient", "create_llm_client"]
