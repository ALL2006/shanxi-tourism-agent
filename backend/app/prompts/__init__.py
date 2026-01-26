"""
提示词系统模块
"""
from .prompt_builder import PromptBuilder, get_prompt_builder
from .templates.base import PromptTemplate, PromptVariables
from .templates.chat import ChatPromptTemplate, ChatVariables
from .templates.itinerary import ItineraryPromptTemplate, ItineraryVariables
from .templates.recommendation import RecommendationPromptTemplate, RecommendationVariables

__all__ = [
    "PromptBuilder",
    "get_prompt_builder",
    "PromptTemplate",
    "PromptVariables",
    "ChatPromptTemplate",
    "ChatVariables",
    "ItineraryPromptTemplate",
    "ItineraryVariables",
    "RecommendationPromptTemplate",
    "RecommendationVariables"
]
