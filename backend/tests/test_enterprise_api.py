"""
企业端API测试
"""
from fastapi.testclient import TestClient
import pytest


def test_get_enterprise_dashboard(client: TestClient, enterprise_headers):
    """测试获取企业仪表板数据"""
    response = client.get("/api/v1/enterprise/dashboard", headers=enterprise_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "total_visitors" in data["data"]
    assert "today_visitors" in data["data"]
    assert "popular_spots" in data["data"]


def test_get_customer_analytics(client: TestClient, enterprise_headers):
    """测试获取客户分析数据"""
    response = client.get(
        "/api/v1/enterprise/analytics/customers",
        headers=enterprise_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "customer_sources" in data["data"]
    assert "age_distribution" in data["data"]
    assert "preferences" in data["data"]
    # 修复：avg_stay_days 和 avg_spend 在 summary 下面
    assert "summary" in data["data"]
    assert "avg_stay_days" in data["data"]["summary"]
    assert "avg_spend" in data["data"]["summary"]


def test_get_marketing_analysis(client: TestClient, enterprise_headers):
    """测试获取营销分析"""
    response = client.get(
        "/api/v1/enterprise/analysis/marketing",
        headers=enterprise_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "opportunities" in data["data"]
    assert "channel_performance" in data["data"]


def test_get_operations_report(client: TestClient, enterprise_headers):
    """测试获取运营报告"""
    response = client.get(
        "/api/v1/enterprise/reports/operations?days=7",
        headers=enterprise_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "summary" in data["data"]
    assert "trends" in data["data"]
    assert "recommendations" in data["data"]


def test_get_enterprise_alerts(client: TestClient, enterprise_headers):
    """测试获取企业预警信息"""
    response = client.get(
        "/api/v1/enterprise/alerts",
        headers=enterprise_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert isinstance(data["data"], list)


def test_enterprise_data_source_switch(client: TestClient, enterprise_headers):
    """测试企业端数据源切换"""
    response = client.get(
        "/api/v1/enterprise/dashboard?source=mock",
        headers=enterprise_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["meta"]["data_source"] == "mock"


def test_enterprise_data_source_real(client: TestClient, enterprise_headers):
    """测试企业端真实数据源（fallback到mock）"""
    response = client.get(
        "/api/v1/enterprise/dashboard?source=real",
        headers=enterprise_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["meta"]["data_source"] == "real"
