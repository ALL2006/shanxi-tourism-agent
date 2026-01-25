"""
Pytest配置和测试fixtures
"""
import pytest
from fastapi.testclient import TestClient
from sys import path
from pathlib import Path

# 添加backend目录到Python路径
backend_dir = Path(__file__).parent.parent
path.insert(0, str(backend_dir))

from app.main import app


@pytest.fixture
def client():
    """测试客户端fixture"""
    return TestClient(app)


@pytest.fixture
def tourist_headers():
    """游客端请求头"""
    return {"Content-Type": "application/json"}


@pytest.fixture
def enterprise_headers():
    """企业端请求头"""
    return {"Content-Type": "application/json"}


@pytest.fixture
def government_headers():
    """政府端请求头"""
    return {"Content-Type": "application/json"}
