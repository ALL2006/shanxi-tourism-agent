"""
提示词模板模块
"""
from .base import PromptTemplate, PromptVariables
from .chat import ChatPromptTemplate, ChatVariables
from .itinerary import ItineraryPromptTemplate, ItineraryVariables
from .recommendation import RecommendationPromptTemplate, RecommendationVariables

# 模板注册表
_templates = {
    "chat": ChatPromptTemplate,
    "itinerary": ItineraryPromptTemplate,
    "recommendation": RecommendationPromptTemplate
}


def get_template(template_name: str) -> PromptTemplate:
    """获取指定模板"""
    template_class = _templates.get(template_name)
    if template_class:
        return template_class()
    raise ValueError(f"模板 '{template_name}' 不存在")


def list_templates() -> list:
    """列出所有模板名称"""
    return list(_templates.keys())


__all__ = [
    "PromptTemplate",
    "PromptVariables",
    "ChatPromptTemplate",
    "ChatVariables",
    "ItineraryPromptTemplate",
    "ItineraryVariables",
    "RecommendationPromptTemplate",
    "RecommendationVariables",
    "get_template",
    "list_templates"
]
