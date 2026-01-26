"""
Agent工具注册表
管理所有可用的Agent工具
"""
from typing import Dict
from .base import BaseTool

# 工具注册表（单例）
_all_tools: Dict[str, BaseTool] = None


def get_all_tools() -> Dict[str, BaseTool]:
    """
    获取所有可用工具（单例）

    Returns:
        工具字典 {tool_name: tool_instance}
    """
    global _all_tools
    if _all_tools is None:
        from .weather_tool import WeatherTool
        from .attraction_tool import AttractionTool
        from .route_tool import RouteTool
        from .hotel_tool import HotelTool
        from .knowledge_tool import KnowledgeTool
        from .recommendation_tool import RecommendationTool

        _all_tools = {
            "weather_tool": WeatherTool(),
            "attraction_tool": AttractionTool(),
            "route_tool": RouteTool(),
            "hotel_tool": HotelTool(),
            "knowledge_tool": KnowledgeTool(),
            "recommendation_tool": RecommendationTool(),
        }
    return _all_tools


def get_tool(tool_name: str) -> BaseTool:
    """
    获取指定工具

    Args:
        tool_name: 工具名称

    Returns:
        工具实例

    Raises:
        KeyError: 工具不存在
    """
    tools = get_all_tools()
    if tool_name not in tools:
        raise KeyError(f"工具 '{tool_name}' 不存在")
    return tools[tool_name]


def list_tools() -> list:
    """
    列出所有可用工具名称

    Returns:
        工具名称列表
    """
    return list(get_all_tools().keys())


__all__ = [
    "BaseTool",
    "ToolInput",
    "ToolOutput",
    "get_all_tools",
    "get_tool",
    "list_tools"
]
