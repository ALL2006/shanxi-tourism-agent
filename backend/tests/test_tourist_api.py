"""
游客端API测试
"""
from fastapi.testclient import TestClient
import pytest


def test_get_attractions(client: TestClient, tourist_headers):
    """测试获取景点列表"""
    response = client.get("/api/v1/tourist/attractions", headers=tourist_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "data" in data
    assert len(data["data"]) > 0
    # 检查景点数据结构
    attraction = data["data"][0]
    assert "id" in attraction
    assert "name" in attraction
    assert "city" in attraction
    assert "rating" in attraction
    # 验证数据源标识
    assert "meta" in data
    assert "data_source" in data["meta"]


def test_get_attractions_with_city_filter(client: TestClient, tourist_headers):
    """测试按城市筛选景点"""
    response = client.get(
        "/api/v1/tourist/attractions?city=太原",
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    # 验证所有返回的景点都是太原的
    for attraction in data["data"]:
        assert attraction["city"] == "太原"


def test_get_attractions_with_tag_filter(client: TestClient, tourist_headers):
    """测试按标签筛选景点"""
    response = client.get(
        "/api/v1/tourist/attractions?tags=世界遗产",
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True


def test_get_attraction_detail(client: TestClient, tourist_headers):
    """测试获取景点详情"""
    response = client.get(
        "/api/v1/tourist/attractions/pingyao",
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["id"] == "pingyao"
    assert data["data"]["name"] == "平遥古城"


def test_get_attraction_detail_not_found(client: TestClient, tourist_headers):
    """测试获取不存在的景点"""
    response = client.get(
        "/api/v1/tourist/attractions/nonexistent",
        headers=tourist_headers
    )
    assert response.status_code == 404


def test_tourist_chat(client: TestClient, tourist_headers):
    """测试智能对话"""
    request_data = {
        "message": "请推荐一些山西的景点",
        "role": "tourist",
        "session_id": "test_session_123"
    }
    response = client.post(
        "/api/v1/tourist/chat",
        json=request_data,
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "reply" in data["data"]
    assert "suggestions" in data["data"]


def test_plan_itinerary(client: TestClient, tourist_headers):
    """测试行程规划"""
    request_data = {
        "days": 3,
        "start_city": "太原",
        "preferences": ["古建筑", "历史"]
    }
    response = client.post(
        "/api/v1/tourist/plan",
        json=request_data,
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    # 修复：数据结构是 itinerary 不是 plans
    assert "itinerary" in data["data"]
    assert len(data["data"]["itinerary"]) == 3


def test_get_recommendations(client: TestClient, tourist_headers):
    """测试个性化推荐"""
    # 修复：URL路径改为 /recommendations
    response = client.get(
        "/api/v1/tourist/recommendations?preferences=古建筑&limit=3",
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert len(data["data"]) <= 3


def test_get_realtime_info(client: TestClient, tourist_headers):
    """测试获取实时信息"""
    # 修复：URL路径改为 /realtime
    response = client.get(
        "/api/v1/tourist/realtime",
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "weather" in data["data"]
    # 修复：移除不存在的字段检查，或改为检查存在的字段
    assert "visitor_today" in data["data"]


def test_data_source_switch_mock(client: TestClient, tourist_headers):
    """测试数据源切换（mock）"""
    response = client.get(
        "/api/v1/tourist/attractions?source=mock",
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["meta"]["data_source"] == "mock"


def test_data_source_switch_real(client: TestClient, tourist_headers):
    """测试数据源切换（real，当前fallback到mock）"""
    response = client.get(
        "/api/v1/tourist/attractions?source=real",
        headers=tourist_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    # 当前真实数据源会fallback到mock，但meta标识应该是real
    assert data["meta"]["data_source"] == "real"
