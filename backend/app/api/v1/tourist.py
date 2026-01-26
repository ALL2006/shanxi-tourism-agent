"""
游客端API路由
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
import logging

from app.models.common import (
    ApiResponse, ChatRequest, ChatResponse,
    Attraction, ItineraryRequest,
    HotelSearchRequest, BookingRequest
)
from datetime import date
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


# ========== 酒店预订API ==========

@router.get("/hotels", response_model=ApiResponse[list])
async def search_hotels(
    city: Optional[str] = None,
    check_in: Optional[str] = None,
    check_out: Optional[str] = None,
    guests: int = 2,
    price_min: Optional[int] = None,
    price_max: Optional[int] = None,
    hotel_type: Optional[str] = None,
    limit: int = 20,
    source: Optional[str] = None
):
    """
    搜索酒店

    - **city**: 城市名称
    - **check_in**: 入住日期 (YYYY-MM-DD)
    - **check_out**: 退房日期 (YYYY-MM-DD)
    - **guests**: 客人数
    - **price_min**: 最低价格
    - **price_max**: 最高价格
    - **hotel_type**: 酒店类型
    - **limit**: 返回数量限制
    - **source**: 数据源选择
    """
    service = get_data_service(source)

    # 解析日期
    check_in_date = date.fromisoformat(check_in) if check_in else None
    check_out_date = date.fromisoformat(check_out) if check_out else None

    hotels = await service.get_hotels(
        city=city,
        check_in=check_in_date,
        check_out=check_out_date,
        guests=guests,
        price_min=price_min,
        price_max=price_max,
        hotel_type=hotel_type,
        limit=limit
    )

    return ApiResponse[list](
        success=True,
        data=hotels,
        message=f"找到{len(hotels)}家酒店",
        meta={"data_source": service.source_type}
    )


@router.get("/hotels/{hotel_id}", response_model=ApiResponse[dict])
async def get_hotel_detail(
    hotel_id: str,
    source: Optional[str] = None
):
    """
    获取酒店详情

    - **hotel_id**: 酒店ID
    - **source**: 数据源选择
    """
    service = get_data_service(source)
    detail = await service.get_hotel_detail(hotel_id)

    if not detail:
        raise HTTPException(status_code=404, detail="酒店不存在")

    return ApiResponse[dict](
        success=True,
        data=detail,
        message="获取酒店详情成功",
        meta={"data_source": service.source_type}
    )


@router.post("/hotels/{hotel_id}/check", response_model=ApiResponse[dict])
async def check_hotel_availability(
    hotel_id: str,
    check_in: str,
    check_out: str,
    guests: int = 2,
    source: Optional[str] = None
):
    """
    检查酒店可用性

    - **hotel_id**: 酒店ID
    - **check_in**: 入住日期 (YYYY-MM-DD)
    - **check_out**: 退房日期 (YYYY-MM-DD)
    - **guests**: 客人数
    - **source**: 数据源选择
    """
    service = get_data_service(source)

    check_in_date = date.fromisoformat(check_in)
    check_out_date = date.fromisoformat(check_out)

    availability = await service.check_hotel_availability(
        hotel_id, check_in_date, check_out_date, guests
    )

    return ApiResponse[dict](
        success=True,
        data=availability,
        message="查询可用性成功",
        meta={"data_source": service.source_type}
    )


@router.post("/hotels/{hotel_id}/book", response_model=ApiResponse[dict])
async def book_hotel(
    hotel_id: str,
    request: BookingRequest,
    source: Optional[str] = None
):
    """
    预订酒店

    - **hotel_id**: 酒店ID
    - **request**: 预订请求
    - **source**: 数据源选择
    """
    service = get_data_service(source)

    check_in_date = date.fromisoformat(request.check_in)
    check_out_date = date.fromisoformat(request.check_out)

    result = await service.book_hotel(
        hotel_id=hotel_id,
        check_in=check_in_date,
        check_out=check_out_date,
        guest_name=request.guest_name,
        guest_phone=request.guest_phone,
        room_type=request.room_type,
        guests=request.guests,
        special_requests=request.special_requests
    )

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message", "预订失败"))

    return ApiResponse[dict](
        success=True,
        data=result,
        message="预订成功",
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


# ========== 智能推荐API ==========

@router.post("/recommendations/attractions", response_model=ApiResponse[list])
async def recommend_attractions(
    user_id: str,
    preferences: Optional[str] = None,
    location: Optional[str] = None,
    season: Optional[str] = None,
    budget: Optional[str] = None,
    limit: int = 10
):
    """
    智能景点推荐

    - **user_id**: 用户ID
    - **preferences**: 偏好标签（逗号分隔）
    - **location**: 位置/城市
    - **season**: 季节
    - **budget**: 预算等级（low/medium/high）
    - **limit**: 推荐数量
    """
    from app.services.recommendation_service import get_recommendation_service

    service = get_recommendation_service()

    pref_list = preferences.split(",") if preferences else None

    recommendations = await service.recommend_attractions(
        user_id=user_id,
        preferences=pref_list,
        location=location,
        season=season,
        budget=budget,
        limit=limit
    )

    return ApiResponse[list](
        success=True,
        data=recommendations,
        message=f"为您推荐{len(recommendations)}个景点",
        meta={"service": "recommendation_engine"}
    )


@router.post("/recommendations/food", response_model=ApiResponse[list])
async def recommend_food(
    user_id: str,
    preferences: Optional[str] = None,
    location: Optional[str] = None,
    limit: int = 10
):
    """
    智能美食推荐

    - **user_id**: 用户ID
    - **preferences**: 偏好标签（逗号分隔）
    - **location**: 位置/城市
    - **limit**: 推荐数量
    """
    from app.services.recommendation_service import get_recommendation_service

    service = get_recommendation_service()

    pref_list = preferences.split(",") if preferences else None

    recommendations = await service.recommend_food(
        user_id=user_id,
        preferences=pref_list,
        location=location,
        limit=limit
    )

    return ApiResponse[list](
        success=True,
        data=recommendations,
        message=f"为您推荐{len(recommendations)}种美食",
        meta={"service": "recommendation_engine"}
    )


@router.post("/recommendations/hotels", response_model=ApiResponse[list])
async def recommend_hotels(
    user_id: str,
    location: Optional[str] = None,
    budget: Optional[str] = None,
    limit: int = 10
):
    """
    智能酒店推荐

    - **user_id**: 用户ID
    - **location**: 位置/城市
    - **budget**: 预算等级（low/medium/high）
    - **limit**: 推荐数量
    """
    from app.services.recommendation_service import get_recommendation_service

    service = get_recommendation_service()

    recommendations = await service.recommend_hotels(
        user_id=user_id,
        location=location,
        budget=budget,
        limit=limit
    )

    return ApiResponse[list](
        success=True,
        data=recommendations,
        message=f"为您推荐{len(recommendations)}家酒店",
        meta={"service": "recommendation_engine"}
    )


@router.post("/recommendations/feedback", response_model=ApiResponse[dict])
async def submit_recommendation_feedback(
    user_id: str,
    item_id: str,
    rating: int,
    item_type: str = "attraction"
):
    """
    提交推荐反馈

    - **user_id**: 用户ID
    - **item_id**: 物品ID
    - **rating**: 评分（1-5）
    - **item_type**: 物品类型（attraction/food/hotel）
    """
    from app.services.recommendation_service import get_recommendation_service

    service = get_recommendation_service()

    result = await service.submit_feedback(
        user_id=user_id,
        item_id=item_id,
        rating=rating,
        item_type=item_type
    )

    return ApiResponse[dict](
        success=True,
        data=result,
        message="感谢您的反馈！"
    )


@router.get("/recommendations/history", response_model=ApiResponse[list])
async def get_recommendation_history(
    user_id: str,
    limit: int = 20
):
    """
    获取推荐历史

    - **user_id**: 用户ID
    - **limit**: 返回数量
    """
    from app.services.recommendation_service import get_recommendation_service

    service = get_recommendation_service()

    history = await service.get_recommendation_history(user_id, limit)

    return ApiResponse[list](
        success=True,
        data=history,
        message=f"获取到{len(history)}条历史记录"
    )
