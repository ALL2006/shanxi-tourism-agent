"""
政府端API测试
"""
from fastapi.testclient import TestClient
import pytest


def test_get_government_dashboard(client: TestClient, government_headers):
    """测试获取政府仪表板数据"""
    response = client.get("/api/v1/government/dashboard", headers=government_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    # 修复：total_visitors 在 overview 下面
    assert "overview" in data["data"]
    assert "total_visitors" in data["data"]["overview"]
    # 验证预警列表存在
    assert "alerts" in data["data"]


def test_get_heatmap_data(client: TestClient, government_headers):
    """测试获取热力图数据"""
    response = client.get(
        "/api/v1/government/heatmap",
        headers=government_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "city_level" in data["data"]
    assert "spot_level" in data["data"]
    # 验证热力图数据结构
    city_data = data["data"]["city_level"][0]
    assert "lat" in city_data
    assert "lon" in city_data
    assert "value" in city_data


def test_get_forecasts(client: TestClient, government_headers):
    """测试获取客流预测"""
    response = client.get(
        "/api/v1/government/forecasts?days=7",
        headers=government_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "daily_forecast" in data["data"]
    assert "regional_forecast" in data["data"]
    assert "risk_assessment" in data["data"]
    # 验证预测天数
    assert len(data["data"]["daily_forecast"]) == 7


def test_get_regional_analysis(client: TestClient, government_headers):
    """测试获取区域分析"""
    response = client.get(
        "/api/v1/government/analysis/regional",
        headers=government_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "visitor_flow" in data["data"]
    assert "regional_ranking" in data["data"]
    assert "economic_impact" in data["data"]


def test_get_government_alerts(client: TestClient, government_headers):
    """测试获取政府预警信息"""
    response = client.get(
        "/api/v1/government/alerts",
        headers=government_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert isinstance(data["data"], list)
    if len(data["data"]) > 0:
        alert = data["data"][0]
        assert "level" in alert
        assert "title" in alert
        assert "message" in alert


def test_get_decision_report(client: TestClient, government_headers):
    """测试获取决策报告"""
    # 修复：使用POST方法而不是GET
    response = client.post(
        "/api/v1/government/reports/decision?report_type=daily",
        headers=government_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "executive_summary" in data["data"]
    assert "key_metrics" in data["data"]
    assert "recommendations" in data["data"]


def test_forecast_days_validation(client: TestClient, government_headers):
    """测试不同预测天数"""
    for days in [3, 7, 14]:
        response = client.get(
            f"/api/v1/government/forecasts?days={days}",
            headers=government_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["daily_forecast"]) == days


def test_government_data_source_switch(client: TestClient, government_headers):
    """测试政府端数据源切换"""
    response = client.get(
        "/api/v1/government/dashboard?source=mock",
        headers=government_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["meta"]["data_source"] == "mock"


def test_government_data_source_real(client: TestClient, government_headers):
    """测试政府端真实数据源（fallback到mock）"""
    response = client.get(
        "/api/v1/government/dashboard?source=real",
        headers=government_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["meta"]["data_source"] == "real"
