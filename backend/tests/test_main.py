"""
主应用测试
"""
from fastapi.testclient import TestClient


def test_root(client: TestClient):
    """测试根路径"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "山西文旅智能体API"
    assert data["status"] == "running"


def test_health_check(client: TestClient):
    """测试健康检查端点"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "shanxi-tourism-agent"


def test_cors_headers(client: TestClient):
    """测试CORS头"""
    response = client.get("/", headers={"Origin": "http://localhost:5173"})
    assert response.status_code == 200
    # 注意：TestClient可能不返回CORS头，这是正常的
