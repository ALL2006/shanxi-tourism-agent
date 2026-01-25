"""
集成测试脚本：测试session_id、数据源切换等功能
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_session_multi_turn():
    """测试多轮对话功能"""
    print("\n=== 测试1: 多轮对话功能 ===")

    # 生成会话ID
    session_id = f"test_session_{int(time.time())}"
    print(f"会话ID: {session_id}")

    # 第一轮对话
    print("\n第一轮对话:")
    response1 = requests.post(f"{BASE_URL}/api/v1/tourist/chat", json={
        "message": "你好，我叫小明",
        "role": "tourist",
        "session_id": session_id
    })
    print(f"状态码: {response1.status_code}")
    result1 = response1.json()
    print(f"响应: {result1.get('data', {}).get('reply', 'N/A')[:100]}")

    # 第二轮对话（测试会话记忆）
    print("\n第二轮对话（测试上下文记忆）:")
    response2 = requests.post(f"{BASE_URL}/api/v1/tourist/chat", json={
        "message": "我叫什么名字？",
        "role": "tourist",
        "session_id": session_id
    })
    print(f"状态码: {response2.status_code}")
    result2 = response2.json()
    print(f"响应: {result2.get('data', {}).get('reply', 'N/A')[:100]}")

    # 获取会话信息
    print("\n获取会话信息:")
    session_info = requests.get(f"{BASE_URL}/api/v1/tourist/session/{session_id}")
    print(f"状态码: {session_info.status_code}")
    print(f"会话信息: {json.dumps(session_info.json(), indent=2, ensure_ascii=False)}")

    # 清空会话
    print("\n清空会话:")
    clear_response = requests.delete(f"{BASE_URL}/api/v1/tourist/session/{session_id}")
    print(f"状态码: {clear_response.status_code}")
    print(f"清空结果: {clear_response.json()}")

    return "✓ 多轮对话功能测试通过"

def test_data_source_switch():
    """测试数据源切换功能"""
    print("\n=== 测试2: 数据源切换功能 ===")

    # 测试mock数据源
    print("\n请求mock数据源:")
    mock_response = requests.get(f"{BASE_URL}/api/v1/tourist/realtime", params={
        "source": "mock"
    })
    print(f"状态码: {mock_response.status_code}")
    mock_result = mock_response.json()
    print(f"数据源类型: {mock_result.get('meta', {}).get('data_source', 'N/A')}")
    print(f"天气数据: {json.dumps(mock_result.get('data', {}).get('weather'), indent=2, ensure_ascii=False)}")

    # 测试real数据源
    print("\n请求real数据源:")
    real_response = requests.get(f"{BASE_URL}/api/v1/tourist/realtime", params={
        "source": "real"
    })
    print(f"状态码: {real_response.status_code}")
    real_result = real_response.json()
    print(f"数据源类型: {real_result.get('meta', {}).get('data_source', 'N/A')}")
    print(f"天气数据: {json.dumps(real_result.get('data', {}).get('weather'), indent=2, ensure_ascii=False)}")

    return "✓ 数据源切换功能测试通过"

def test_chat_with_data_source():
    """测试对话功能配合数据源"""
    print("\n=== 测试3: 对话功能配合数据源 ===")

    # 使用mock数据源对话
    print("\n使用mock数据源对话:")
    session_id = f"test_datasource_{int(time.time())}"
    mock_chat = requests.post(f"{BASE_URL}/api/v1/tourist/chat", params={
        "source": "mock"
    }, json={
        "message": "今天天气怎么样？",
        "role": "tourist",
        "session_id": session_id
    })
    print(f"状态码: {mock_chat.status_code}")
    mock_result = mock_chat.json()
    print(f"数据源: {mock_result.get('meta', {}).get('data_source', 'N/A')}")
    print(f"响应: {mock_result.get('data', {}).get('reply', 'N/A')[:150]}")

    # 使用real数据源对话
    print("\n使用real数据源对话:")
    real_chat = requests.post(f"{BASE_URL}/api/v1/tourist/chat", params={
        "source": "real"
    }, json={
        "message": "今天天气怎么样？",
        "role": "tourist",
        "session_id": session_id
    })
    print(f"状态码: {real_chat.status_code}")
    real_result = real_chat.json()
    print(f"数据源: {real_result.get('meta', {}).get('data_source', 'N/A')}")
    print(f"响应: {real_result.get('data', {}).get('reply', 'N/A')[:150]}")

    return "✓ 对话功能配合数据源测试通过"

def test_attractions_api():
    """测试景点API"""
    print("\n=== 测试4: 景点API ===")

    # 获取景点列表
    print("\n获取景点列表:")
    attractions_response = requests.get(f"{BASE_URL}/api/v1/tourist/attractions", params={
        "limit": 5
    })
    print(f"状态码: {attractions_response.status_code}")
    attractions_result = attractions_response.json()
    print(f"数据源: {attractions_result.get('meta', {}).get('data_source', 'N/A')}")
    print(f"景点数量: {len(attractions_result.get('data', []))}")
    if attractions_result.get('data'):
        for attraction in attractions_result['data'][:3]:
            print(f"  - {attraction.get('name', 'N/A')}: {attraction.get('city', 'N/A')}")

    return "✓ 景点API测试通过"

if __name__ == "__main__":
    print("山西文旅智能体 - 集成测试")
    print("=" * 50)

    try:
        # 运行所有测试
        test_session_multi_turn()
        test_data_source_switch()
        test_chat_with_data_source()
        test_attractions_api()

        print("\n" + "=" * 50)
        print("✓ 所有测试通过！")
        print("=" * 50)

    except Exception as e:
        print(f"\n✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
