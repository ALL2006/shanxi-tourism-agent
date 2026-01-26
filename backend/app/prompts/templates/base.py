"""
提示词模板基类
定义所有提示词模板的基础结构
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class PromptVariables(BaseModel):
    """提示词变量基类"""
    pass


class PromptTemplate(ABC):
    """
    提示词模板基类

    所有提示词模板都应继承此类
    """

    # 模板元数据
    name: str = "base_template"
    description: str = "基础模板描述"
    category: str = "general"
    version: str = "1.0.0"

    # 变量模式
    variables_schema: type[PromptVariables] = PromptVariables

    def __init__(self):
        """初始化模板"""
        self.few_shot_examples: List[Dict[str, Any]] = []

    @abstractmethod
    def build_system_prompt(self, **kwargs) -> str:
        """构建系统提示词"""
        pass

    @abstractmethod
    def build_user_prompt(self, **kwargs) -> str:
        """构建用户提示词"""
        pass

    def add_few_shot_example(self, example: Dict[str, Any]) -> None:
        """添加Few-Shot示例"""
        self.few_shot_examples.append(example)

    def build_few_shot_section(self) -> str:
        """构建Few-Shot示例部分"""
        if not self.few_shot_examples:
            return ""

        examples_text = "\n\n【参考示例】\n"
        for i, example in enumerate(self.few_shot_examples, 1):
            examples_text += f"\n示例{i}：\n"
            examples_text += f"用户：{example.get('user', '')}\n"
            examples_text += f"助手：{example.get('assistant', '')}\n"

        return examples_text

    def render(self, **kwargs) -> Dict[str, str]:
        """
        渲染完整提示词

        Returns:
            包含system和user提示词的字典
        """
        return {
            "system": self.build_system_prompt(**kwargs),
            "user": self.build_user_prompt(**kwargs)
        }

    def get_metadata(self) -> Dict[str, Any]:
        """获取模板元数据"""
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "version": self.version,
            "few_shot_count": len(self.few_shot_examples)
        }

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', version='{self.version}')"
