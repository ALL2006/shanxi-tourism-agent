"""
政府端API路由

提供政府决策指挥舱相关的数据接口，包括：
- 仪表板数据
- 热力图数据
- 客流预测
- 收入预测
- 趋势分析
- 异常检测
"""
import json
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.models.common import ApiResponse
from app.services.factory import get_data_service


router = APIRouter(
    tags=["政府端"],
    responses={
        200: {"description": "成功"},
        400: {"description": "请求参数错误"},
        500: {"description": "服务器内部错误"},
    },
)


def utf8_response(data: dict) -> Response:
    """创建 UTF-8 编码的 JSON 响应"""
    json_str = json.dumps(
        data,
        ensure_ascii=False,
        allow_nan=True
    )
    return Response(
        content=json_str,
        media_type="application/json; charset=utf-8"
    )


@router.get(
    "/dashboard",
    summary="获取政府决策指挥舱数据",
    description="获取政府决策指挥舱的核心指标数据，包括客流量、收入、预警等信息",
    response_description="返回仪表板数据，包含总客流量、预测客流、收入、预警数量等"
)
async def get_government_dashboard(
    region: str = Query(
        "all",
        description="区域筛选，可选值：all（全省）、城市名称（如：太原、大同）",
        examples=["all", "太原", "大同"]
    ),
    source: Optional[str] = Query(
        None,
        description="数据源选择，不传则使用默认数据源",
        examples=["mock", "real"]
    )
):
    """
    获取政府决策指挥舱数据

    参数说明：
    - **region**: 区域筛选，默认为"all"表示全省数据，可指定具体城市
    - **source**: 数据源选择，可选mock或real，默认使用配置的默认数据源

    返回数据包含：
    - total_visitors: 总客流量
    - today_visitors: 今日客流量
    - predicted_visitors: 预测客流量
    - total_revenue: 旅游总收入
    - alerts_count: 预警数量
    """
    service = get_data_service(source)
    data = await service.get_government_dashboard(region)

    return utf8_response({
        "success": True,
        "data": data,
        "message": "获取指挥舱数据成功",
        "meta": {"data_source": service.source_type}
    })


@router.get("/heatmap")
async def get_heatmap_data(
    level: str = "city",
    date: str = "today",
    source: Optional[str] = None
):
    """
    获取客流热力图数据

    - **level**: 空间粒度 (city/spot/region)
    - **date**: 日期
    - **source**: 数据源选择
    """
    service = get_data_service(source)
    data = await service.get_heatmap_data(level, date)

    return utf8_response({
        "success": True,
        "data": data,
        "message": "获取热力图数据成功",
        "meta": {"data_source": service.source_type}
    })


@router.get("/forecasts", response_model=ApiResponse[dict])
async def get_forecasts(
    days: int = 7,
    region: str = "all",
    source: Optional[str] = None
):
    """
    获取客流预测数据

    - **days**: 预测天数
    - **region**: 区域筛选
    - **source**: 数据源选择
    """
    service = get_data_service(source)
    forecasts = await service.get_forecasts(days, region)

    return ApiResponse[dict](
        success=True,
        data=forecasts,
        message="获取预测数据成功",
        meta={"data_source": service.source_type}
    )


@router.get("/analysis/regional", response_model=ApiResponse[dict])
async def get_regional_analysis(source: Optional[str] = None):
    """
    获取区域分析数据

    - **source**: 数据源选择
    """
    service = get_data_service(source)
    analysis = await service.get_regional_analysis()

    return ApiResponse[dict](
        success=True,
        data=analysis,
        message="获取区域分析成功",
        meta={"data_source": service.source_type}
    )


@router.get("/alerts", response_model=ApiResponse[list])
async def get_government_alerts(source: Optional[str] = None):
    """
    获取政府端预警信息

    - **source**: 数据源选择
    """
    service = get_data_service(source)
    alerts = await service.get_government_alerts()

    return ApiResponse[list](
        success=True,
        data=alerts,
        message=f"获取到{len(alerts)}条预警",
        meta={"data_source": service.source_type}
    )


@router.get("/reports/decision", response_model=ApiResponse[dict])
async def get_decision_report(
    report_type: str = "daily",
    date: Optional[str] = None,
    source: Optional[str] = None
):
    """
    获取决策报告

    - **report_type**: 报告类型 (daily/weekly/monthly)
    - **date**: 报告日期 (YYYY-MM-DD)
    - **source**: 数据源选择
    """
    service = get_data_service(source)
    report = await service.get_decision_report(report_type, date)

    return ApiResponse[dict](
        success=True,
        data=report,
        message="获取决策报告成功",
        meta={"data_source": service.source_type}
    )


# ========== 预测分析API ==========

@router.get("/predictions/traffic", response_model=ApiResponse[dict])
async def predict_traffic(
    city: Optional[str] = None,
    days: int = 7
):
    """
    客流量预测

    - **city**: 城市名称（None表示全省）
    - **days**: 预测天数（7/30/90）
    """
    from app.services.prediction_service import get_prediction_service

    service = get_prediction_service()

    prediction = await service.predict_traffic(
        city=city,
        days=days
    )

    return ApiResponse[dict](
        success=True,
        data=prediction,
        message=f"已生成{city or '全省'}未来{days}天客流量预测",
        meta={"service": "prediction_engine"}
    )


@router.get("/predictions/revenue", response_model=ApiResponse[dict])
async def predict_revenue(
    city: Optional[str] = None,
    days: int = 7
):
    """
    收入预测

    - **city**: 城市名称（None表示全省）
    - **days**: 预测天数（7/30/90）
    """
    from app.services.prediction_service import get_prediction_service

    service = get_prediction_service()

    prediction = await service.predict_revenue(
        city=city,
        days=days
    )

    return ApiResponse[dict](
        success=True,
        data=prediction,
        message=f"已生成{city or '全省'}未来{days}天收入预测",
        meta={"service": "prediction_engine"}
    )


@router.get("/predictions/trends", response_model=ApiResponse[dict])
async def get_prediction_trends(
    city: Optional[str] = None
):
    """
    获取趋势分析

    - **city**: 城市名称（None表示全省）
    """
    from app.services.prediction_service import get_prediction_service

    service = get_prediction_service()

    trends = await service.get_trends(city=city)

    return ApiResponse[dict](
        success=True,
        data=trends,
        message="获取趋势分析成功",
        meta={"service": "prediction_engine"}
    )


@router.get("/predictions/anomalies", response_model=ApiResponse[dict])
async def detect_anomalies(
    city: Optional[str] = None,
    threshold: float = 2.0
):
    """
    检测异常值

    - **city**: 城市名称（None表示全部城市）
    - **threshold**: 异常阈值（Z-score倍数）
    """
    from app.services.prediction_service import get_prediction_service

    service = get_prediction_service()

    anomalies = await service.detect_anomalies(
        city=city,
        threshold=threshold
    )

    return ApiResponse[dict](
        success=True,
        data=anomalies,
        message=f"检测到{len(anomalies.get('anomalies', []))}个异常",
        meta={"service": "prediction_engine"}
    )


@router.get("/predictions/metrics", response_model=ApiResponse[dict])
async def get_prediction_metrics():
    """
    获取预测模型性能指标
    """
    from app.services.prediction_service import get_prediction_service

    service = get_prediction_service()

    metrics = await service.get_model_metrics()

    return ApiResponse[dict](
        success=True,
        data=metrics,
        message="获取模型指标成功",
        meta={"service": "prediction_engine"}
    )
