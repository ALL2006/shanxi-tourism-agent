"""快速API测试"""
import requests
import json

BASE_URL = "http://localhost:8001"  # 修改为使用的端口

print("=" * 60)
print("山西文旅智能体 - API功能测试")
print("=" * 60)

# 测试1: 健康检查
print("\n[TEST 1] 健康检查")
r = requests.get(f"{BASE_URL}/api/health")
print(f"状态码: {r.status_code}")
print(f"响应: {json.dumps(r.json(), ensure_ascii=False)}")

# 测试2: Chat API
print("\n[TEST 2] Chat API - 第一轮对话")
session_id = "test_session_001"
r = requests.post(f"{BASE_URL}/api/v1/tourist/chat", json={
    "message": "你好，我叫张三",
    "role": "tourist",
    "session_id": session_id
})
print(f"状态码: {r.status_code}")
result = r.json()
print(f"成功: {result.get('success')}")
print(f"响应: {result.get('data', {}).get('reply', 'N/A')[:80]}")

# 测试3: 第二轮对话（测试会话记忆）
print("\n[TEST 3] Chat API - 第二轮对话（测试上下文记忆）")
r = requests.post(f"{BASE_URL}/api/v1/tourist/chat", json={
    "message": "我叫什么名字？",
    "role": "tourist",
    "session_id": session_id
})
print(f"状态码: {r.status_code}")
result = r.json()
print(f"成功: {result.get('success')}")
print(f"响应: {result.get('data', {}).get('reply', 'N/A')[:80]}")

# 测试4: 景点列表
print("\n[TEST 4] 景点列表API")
r = requests.get(f"{BASE_URL}/api/v1/tourist/attractions", params={"limit": 3})
print(f"状态码: {r.status_code}")
result = r.json()
print(f"成功: {result.get('success')}")
print(f"数据源: {result.get('meta', {}).get('data_source', 'N/A')}")
if result.get('data'):
    for i, attr in enumerate(result['data'][:3], 1):
        print(f"  {i}. {attr.get('name', 'N/A')} ({attr.get('city', 'N/A')})")

# 测试5: 数据源切换 - mock
print("\n[TEST 5] 数据源切换 - Mock")
r = requests.get(f"{BASE_URL}/api/v1/tourist/attractions", params={"source": "mock", "limit": 1})
print(f"状态码: {r.status_code}")
result = r.json()
print(f"成功: {result.get('success')}")
print(f"数据源: {result.get('meta', {}).get('data_source', 'N/A')}")

# 测试6: 数据源切换 - real
print("\n[TEST 6] 数据源切换 - Real")
r = requests.get(f"{BASE_URL}/api/v1/tourist/attractions", params={"source": "real", "limit": 1})
print(f"状态码: {r.status_code}")
result = r.json()
print(f"成功: {result.get('success')}")
print(f"数据源: {result.get('meta', {}).get('data_source', 'N/A')}")

# 测试7: 会话管理 - 清空会话
print("\n[TEST 7] 会话管理 - 清空会话")
r = requests.delete(f"{BASE_URL}/api/v1/tourist/session/{session_id}")
print(f"状态码: {r.status_code}")
print(f"响应: {json.dumps(r.json(), ensure_ascii=False)}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
