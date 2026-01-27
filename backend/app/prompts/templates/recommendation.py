"""
推荐提示词模板
用于景点和美食推荐
"""
import logging
from typing import List, Optional
from .base import PromptTemplate, PromptVariables

logger = logging.getLogger(__name__)


class RecommendationVariables(PromptVariables):
    """推荐模板变量"""
    user_preferences: List[str]
    current_location: Optional[str] = None
    season: Optional[str] = None
    group_type: Optional[str] = None


class RecommendationPromptTemplate(PromptTemplate):
    """推荐提示词模板"""

    name = "recommendation_template"
    description = "景点推荐提示词模板"
    category = "recommendation"
    version = "1.0.0"
    variables_schema = RecommendationVariables

    def build_system_prompt(self, **kwargs) -> str:
        """构建系统提示词"""
        return """你是山西旅游推荐专家，擅长根据游客偏好推荐最适合的山西景点和路线。

【推荐原则】
1. 基于用户兴趣偏好推荐景点
2. 考虑地理位置和季节因素
3. 提供多种选择（必游景点+小众景点）
4. 给出推荐理由和实用建议
5. 避免过度推荐，精选3-5个最合适的

【回答格式】
推荐3-5个景点/路线，每个包含：
- 景点名称
- 推荐理由（1-2句话）
- 适合人群
- 最佳游览时间
- 实用建议
"""

    def build_user_prompt(self, **kwargs) -> str:
        """构建用户提示词"""
        preferences = kwargs.get("user_preferences", [])
        location = kwargs.get("current_location", "不限")
        season = kwargs.get("season", "当前季节")
        group_type = kwargs.get("group_type", "一般游客")

        prompt = f"""请为我推荐山西旅游景点。

我的偏好：{', '.join(preferences)}
当前位置/出发地：{location}
季节：{season}
出行类型：{group_type}

请推荐3-5个最适合的景点，并说明推荐理由。
"""
        return prompt
