"""
提示词构建器
构建和管理提示词模板
"""
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)


class PromptBuilder:
    """
    提示词构建器

    负责选择合适的模板并构建提示词
    """

    def __init__(self):
        """初始化构建器"""
        self.logger = logging.getLogger(__name__)
        self._load_templates()

    def _load_templates(self):
        """加载所有提示词模板"""
        from app.prompts.templates import (
            ChatPromptTemplate,
            ItineraryPromptTemplate,
            RecommendationPromptTemplate
        )

        self.templates = {
            "chat": ChatPromptTemplate(),
            "itinerary": ItineraryPromptTemplate(),
            "recommendation": RecommendationPromptTemplate()
        }

        self.logger.info(f"加载 {len(self.templates)} 个提示词模板")

    def build_prompt(
        self,
        template_name: str,
        variables: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        从模板构建提示词

        Args:
            template_name: 模板名称
            variables: 模板变量

        Returns:
            包含system和user提示词的字典
        """
        template = self.templates.get(template_name)
        if not template:
            self.logger.warning(f"模板 '{template_name}' 不存在，使用聊天模板")
            template = self.templates.get("chat")

        # 渲染提示词
        prompts = template.render(**variables)
        return prompts

    def build_chat_prompt(
        self,
        user_message: str,
        context: Optional[str] = None,
        rag_content: Optional[str] = None,
        history_summary: Optional[str] = None
    ) -> Dict[str, str]:
        """
        构建聊天提示词

        Args:
            user_message: 用户消息
            context: 附加上下文
            rag_content: RAG检索内容
            history_summary: 对话历史摘要

        Returns:
            包含system和user提示词的字典
        """
        return self.build_prompt(
            template_name="chat",
            variables={
                "user_message": user_message,
                "context": context,
                "rag_content": rag_content,
                "history_summary": history_summary
            }
        )

    def build_itinerary_prompt(
        self,
        days: int,
        city: str,
        preferences: List[str],
        budget: Optional[int] = None
    ) -> Dict[str, str]:
        """
        构建行程规划提示词

        Args:
            days: 天数
            city: 城市
            preferences: 偏好列表
            budget: 预算

        Returns:
            包含system和user提示词的字典
        """
        return self.build_prompt(
            template_name="itinerary",
            variables={
                "days": days,
                "city": city,
                "preferences": preferences,
                "budget": budget
            }
        )

    def build_recommendation_prompt(
        self,
        user_preferences: List[str],
        current_location: Optional[str] = None,
        season: Optional[str] = None,
        group_type: Optional[str] = None
    ) -> Dict[str, str]:
        """
        构建推荐提示词

        Args:
            user_preferences: 用户偏好
            current_location: 当前位置
            season: 季节
            group_type: 出行类型

        Returns:
            包含system和user提示词的字典
        """
        return self.build_prompt(
            template_name="recommendation",
            variables={
                "user_preferences": user_preferences,
                "current_location": current_location,
                "season": season,
                "group_type": group_type
            }
        )

    def add_few_shot_example(
        self,
        template_name: str,
        example: Dict[str, Any]
    ) -> None:
        """添加Few-Shot示例到模板"""
        template = self.templates.get(template_name)
        if template:
            template.add_few_shot_example(example)
            self.logger.info(f"为模板 '{template_name}' 添加Few-Shot示例")

    def get_template_metadata(self, template_name: str) -> Optional[Dict[str, Any]]:
        """获取模板元数据"""
        template = self.templates.get(template_name)
        if template:
            return template.get_metadata()
        return None

    def list_templates(self) -> List[str]:
        """列出所有模板名称"""
        return list(self.templates.keys())


# 全局单例
_prompt_builder: Optional[PromptBuilder] = None


def get_prompt_builder() -> PromptBuilder:
    """获取提示词构建器单例"""
    global _prompt_builder
    if _prompt_builder is None:
        _prompt_builder = PromptBuilder()
    return _prompt_builder
