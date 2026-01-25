"""
企业端API路由
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

from app.models.common import ApiResponse
from app.services.factory import get_data_service


router = APIRouter()


@router.get("/dashboard")
async def get_enterprise_dashboard(
    time_range: str = "7d",
    source: Optional[str] = None
):
    """
    获取企业端仪表板数据

    - **time_range**: 时间范围 (7d/30d/90d)
    - **source**: 数据源选择
    """
    service = get_data_service(source)
    stats = await service.get_dashboard_stats(time_range)

    # 直接返回dict确保meta字段被序列化
    return {
        "success": True,
        "data": stats,
        "message": "获取仪表板数据成功",
        "meta": {"data_source": service.source_type}
    }


@router.get("/analytics/customers", response_model=ApiResponse[dict])
async def get_customer_analytics(
    dimension: str = "all",
    source: Optional[str] = None
):
    """
    获取客户分析数据

    - **dimension**: 分析维度 (all/region/age/preference)
    - **source**: 数据源选择
    """
    service = get_data_service(source)
    analytics = await service.get_customer_analytics(dimension)

    return ApiResponse[dict](
        success=True,
        data=analytics,
        message="获取客户分析数据成功",
        meta={"data_source": service.source_type}
    )


@router.get("/analysis/marketing", response_model=ApiResponse[dict])
async def get_marketing_analysis(source: Optional[str] = None):
    """
    获取营销分析

    - **source**: 数据源选择
    """
    service = get_data_service(source)
    analysis = await service.get_marketing_analysis()

    return ApiResponse[dict](
        success=True,
        data=analysis,
        message="获取营销分析成功",
        meta={"data_source": service.source_type}
    )


@router.get("/reports/operations", response_model=ApiResponse[dict])
async def get_operations_report(
    days: int = 7,
    format_type: str = "summary",
    source: Optional[str] = None
):
    """
    获取运营报告

    - **days**: 统计天数
    - **format_type**: 报告格式 (summary/detail)
    - **source**: 数据源选择
    """
    service = get_data_service(source)
    report = await service.get_operations_report(days, format_type)

    return ApiResponse[dict](
        success=True,
        data=report,
        message="获取运营报告成功",
        meta={"data_source": service.source_type}
    )


@router.get("/alerts", response_model=ApiResponse[list])
async def get_enterprise_alerts(source: Optional[str] = None):
    """
    获取企业端预警信息

    - **source**: 数据源选择
    """
    service = get_data_service(source)
    alerts = await service.get_enterprise_alerts()

    return ApiResponse[list](
        success=True,
        data=alerts,
        message=f"获取到{len(alerts)}条预警",
        meta={"data_source": service.source_type}
    )
