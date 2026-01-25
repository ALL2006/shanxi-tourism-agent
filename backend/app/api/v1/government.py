"""
政府端API路由
"""
import json
from fastapi import APIRouter, HTTPException
from typing import Optional
from fastapi.responses import Response

from app.models.common import ApiResponse
from app.services.factory import get_data_service


router = APIRouter()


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


@router.get("/dashboard")
async def get_government_dashboard(
    region: str = "all",
    source: Optional[str] = None
):
    """
    获取政府决策指挥舱数据

    - **region**: 区域筛选
    - **source**: 数据源选择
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
