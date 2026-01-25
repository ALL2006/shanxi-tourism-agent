"""
通用数据模型
"""
import json
from typing import Generic, TypeVar, Optional
from pydantic import BaseModel, Field, ConfigDict

T = TypeVar('T')


class ApiResponse(BaseModel, Generic[T]):
    """统一API响应格式"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "data": {},
                "message": "操作成功",
                "error": None,
                "meta": {"data_source": "mock", "timestamp": "2026-01-01T12:00:00"}
            }
        },
        # 配置 JSON 序列化器使用 ensure_ascii=False
        json_serializer=lambda v: json.dumps(v, ensure_ascii=False)
    )

    success: bool = Field(..., description="请求是否成功")
    data: Optional[T] = Field(None, description="响应数据")
    message: Optional[str] = Field(None, description="响应消息")
    error: Optional[str] = Field(None, description="错误信息")
    meta: Optional[dict] = Field(default_factory=dict, description="元数据（数据源、时间戳等）")


class ChatRequest(BaseModel):
    """聊天请求"""
    message: str = Field(..., description="用户消息", min_length=1)
    role: str = Field("tourist", description="用户角色: tourist/enterprise/government")
    session_id: Optional[str] = Field(None, description="会话ID")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "我想去平遥古城玩两天",
                "role": "tourist",
                "session_id": "session_123"
            }
        }


class ChatResponse(BaseModel):
    """聊天响应"""
    reply: str = Field(..., description="AI回复")
    suggestions: list[str] = Field(default_factory=list, description="建议问题")
    data: Optional[dict] = Field(None, description="附加数据")


class Attraction(BaseModel):
    """景点信息"""
    id: str = Field(..., description="景点ID")
    name: str = Field(..., description="景点名称")
    city: str = Field(..., description="所在城市")
    description: str = Field(..., description="景点描述")
    rating: float = Field(..., ge=0, le=5, description="评分")
    tags: list[str] = Field(default_factory=list, description="标签")
    image_url: Optional[str] = Field(None, description="图片URL")


class ItineraryRequest(BaseModel):
    """行程规划请求"""
    days: int = Field(..., ge=1, le=7, description="游玩天数")
    preferences: list[str] = Field(default_factory=list, description="偏好标签")
    start_city: str = Field("太原", description="起始城市")

    class Config:
        json_schema_extra = {
            "example": {
                "days": 3,
                "preferences": ["古建筑", "美食"],
                "start_city": "太原"
            }
        }


class DashboardStats(BaseModel):
    """仪表板统计数据"""
    total_visitors: int = Field(..., description="总游客数")
    today_visitors: int = Field(..., description="今日游客数")
    forecast_visitors: int = Field(..., description="预测游客数")
    alert_count: int = Field(..., description="预警数量")
    popular_spots: list[dict] = Field(default_factory=list, description="热门景点")
