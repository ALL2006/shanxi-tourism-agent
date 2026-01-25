"""
游客端API路由
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
import logging

from app.models.common import (
    ApiResponse, ChatRequest, ChatResponse,
    Attraction, ItineraryRequest
)
from app.services.factory import get_data_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/attractions", response_model=ApiResponse[list])
async def get_attractions(
    city: Optional[str] = None,
    tags: Optional[str] = None,
    limit: int = 20,
    source: Optional[str] = None  # 数据源选择
):
    """
    获取景点列表

    - **city**: 城市筛选
    - **tags**: 标签筛选（逗号分隔）
    - **limit**: 返回数量限制
    - **source**: 数据源选择（mock/real）
    """
    try:
        # 获取数据服务
        service = get_data_service(source)

        # 解析标签
        tag_list = tags.split(",") if tags else None

        # 调用数据服务
        attractions = await service.get_attractions(city, tag_list, limit)

        return ApiResponse[list](
            success=True,
            data=attractions,
            message=f"获取到{len(attractions)}个景点",
            meta={"data_source": service.source_type}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/attractions/{attraction_id}", response_model=ApiResponse[dict])
async def get_attraction_detail(
    attraction_id: str,
    source: Optional[str] = None
):
    """获取景点详情"""
    service = get_data_service(source)
    detail = await service.get_attraction_detail(attraction_id)

    if not detail:
        raise HTTPException(status_code=404, detail="景点不存在")

    return ApiResponse[dict](
        success=True,
        data=detail,
        message="获取景点详情成功",
        meta={"data_source": service.source_type}
    )


@router.post("/chat", response_model=ApiResponse[dict])
async def tourist_chat(
    request: ChatRequest,
    source: Optional[str] = None
):
    """
    游客智能对话

    - **message**: 用户消息
    - **role**: 用户角色
    - **session_id**: 会话ID
    - **source**: 数据源选择
    """
    logger.info(f"[API] Chat request: message={request.message}, session_id={request.session_id}, source={source}")
    service = get_data_service(source)
    logger.info(f"[API] Service type: {service.source_type}, Service class: {type(service).__name__}")

    response = await service.chat(
        message=request.message,
        session_id=request.session_id,
        context={"role": request.role}
    )

    return ApiResponse[dict](
        success=True,
        data=response,
        message="对话成功",
        meta={"data_source": service.source_type}
    )


@router.post("/plan", response_model=ApiResponse[dict])
async def plan_itinerary(
    request: ItineraryRequest,
    source: Optional[str] = None
):
    """
    行程规划

    - **days**: 游玩天数
    - **preferences**: 偏好标签
    - **start_city**: 起始城市
    - **source**: 数据源选择
    """
    service = get_data_service(source)

    itinerary = await service.plan_itinerary(
        days=request.days,
        city=request.start_city,
        preferences=request.preferences
    )

    return ApiResponse[dict](
        success=True,
        data=itinerary,
        message=f"已为您生成{request.days}天行程规划",
        meta={"data_source": service.source_type}
    )


@router.get("/recommendations", response_model=ApiResponse[list])
async def get_recommendations(
    preferences: Optional[str] = None,
    limit: int = 5,
    source: Optional[str] = None
):
    """
    个性化推荐

    - **preferences**: 偏好标签（逗号分隔）
    - **limit**: 推荐数量
    - **source**: 数据源选择
    """
    service = get_data_service(source)

    # 解析偏好标签
    pref_list = preferences.split(",") if preferences else None

    # 获取所有景点
    all_attractions = await service.get_attractions(limit=100)

    # 根据偏好筛选和排序
    if pref_list:
        scored_attractions = []
        for a in all_attractions:
            score = sum(1 for tag in a.get("tags", []) if tag in pref_list)
            scored_attractions.append((a, score))
        scored_attractions.sort(key=lambda x: x[1], reverse=True)
        attractions = [a[0] for a in scored_attractions if a[1] > 0]
    else:
        attractions = all_attractions

    return ApiResponse[list](
        success=True,
        data=attractions[:limit],
        message=f"为您推荐{min(limit, len(attractions))}个景点",
        meta={"data_source": service.source_type}
    )


@router.get("/realtime", response_model=ApiResponse[dict])
async def get_realtime_info(source: Optional[str] = None):
    """
    获取实时旅游信息

    - **source**: 数据源选择
    """
    service = get_data_service(source)

    # 调试信息
    logger.info(f"[DEBUG] get_realtime_info called, service type: {type(service).__name__}, source_type: {service.source_type}")

    info = await service.get_realtime_info()

    # 调试信息
    logger.info(f"[DEBUG] get_realtime_info result keys: {list(info.keys())}")
    if "weather" in info:
        logger.info(f"[DEBUG] weather keys: {list(info['weather'].keys())}")

    return ApiResponse[dict](
        success=True,
        data=info,
        message="获取实时信息成功",
        meta={"data_source": service.source_type}
    )


# ========== 会话管理API ==========

@router.get("/session/{session_id}", response_model=ApiResponse[dict])
async def get_session_info(session_id: str):
    """
    获取会话信息

    - **session_id**: 会话ID
    """
    from app.services.session_manager import get_session_manager

    session_mgr = get_session_manager()
    info = session_mgr.get_session_info(session_id)

    if not info:
        raise HTTPException(status_code=404, detail="会话不存在")

    return ApiResponse[dict](
        success=True,
        data=info,
        message="获取会话信息成功"
    )


@router.delete("/session/{session_id}", response_model=ApiResponse[dict])
async def clear_session(session_id: str):
    """
    清空会话历史

    - **session_id**: 会话ID
    """
    from app.services.session_manager import get_session_manager

    session_mgr = get_session_manager()
    success = session_mgr.clear_session(session_id)

    if not success:
        raise HTTPException(status_code=404, detail="会话不存在")

    return ApiResponse[dict](
        success=True,
        data={"session_id": session_id, "cleared": True},
        message="会话已清空"
    )
