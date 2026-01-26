"""
Agent工具基类
定义所有Agent工具的接口和基础功能
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)


class ToolInput(BaseModel):
    """工具输入基类"""
    pass


class ToolOutput(BaseModel):
    """工具输出基类"""
    success: bool = Field(True, description="执行是否成功")
    data: Optional[Dict[str, Any]] = Field(None, description="返回数据")
    error: Optional[str] = Field(None, description="错误信息")
    execution_time: float = Field(0.0, description="执行时间（秒）")


class BaseTool(ABC):
    """
    Agent工具基类

    所有Agent工具都应继承此类并实现execute方法
    """
    # 工具元数据（子类需要覆盖）
    name: str = "base_tool"
    description: str = "基础工具描述"
    version: str = "1.0.0"
    category: str = "general"

    # 输入输出模式
    input_schema: type[ToolInput] = ToolInput
    output_schema: type[ToolOutput] = ToolOutput

    def __init__(self):
        """初始化工具"""
        self.logger = logging.getLogger(f"Tool.{self.name}")

    @abstractmethod
    async def execute(self, input_data: ToolInput) -> ToolOutput:
        """
        执行工具逻辑

        Args:
            input_data: 工具输入参数

        Returns:
            ToolOutput: 执行结果
        """
        pass

    async def validate_input(self, input_data: Dict[str, Any]) -> ToolInput:
        """
        验证并解析输入数据

        Args:
            input_data: 原始输入字典

        Returns:
            ToolInput: 验证后的输入对象

        Raises:
            ValueError: 输入验证失败
        """
        try:
            return self.input_schema(**input_data)
        except Exception as e:
            raise ValueError(f"输入验证失败: {str(e)}")

    def get_metadata(self) -> Dict[str, Any]:
        """
        获取工具元数据（用于LLM上下文）

        Returns:
            工具元数据字典
        """
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "category": self.category,
            "input_schema": self.input_schema.model_json_schema(),
            "output_schema": self.output_schema.model_json_schema()
        }

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', version='{self.version}')"
