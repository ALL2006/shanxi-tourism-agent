"""
通过API测试会话历史功能
"""
import asyncio
import httpx


async def test_chat_with_session():
    """测试带会话的API对话"""

    print("=" * 60)
    print("API会话历史测试")
    print("=" * 60)

    base_url = "http://localhost:8000"
    session_id = "api_test_session_001"

    async with httpx.AsyncClient() as client:
        # 第1轮对话
        print("\n--- 第1轮对话 ---")
        response1 = await client.post(
            f"{base_url}/api/v1/tourist/chat",
            json={
                "message": "你好，我想去山西旅游",
                "role": "tourist",
                "session_id": session_id
            }
        )
        result1 = response1.json()
        print(f"用户: 你好，我想去山西旅游")
        print(f"助手: {result1['data']['reply'][:80]}...")

        # 第2轮对话
        print("\n--- 第2轮对话 ---")
        response2 = await client.post(
            f"{base_url}/api/v1/tourist/chat",
            json={
                "message": "推荐几个必去的景点",
                "role": "tourist",
                "session_id": session_id
            }
        )
        result2 = response2.json()
        print(f"用户: 推荐几个必去的景点")
        print(f"助手: {result2['data']['reply'][:80]}...")

        # 第3轮对话（测试上下文记忆）
        print("\n--- 第3轮对话（测试上下文记忆）---")
        response3 = await client.post(
            f"{base_url}/api/v1/tourist/chat",
            json={
                "message": "这些景点有什么门票优惠吗？",
                "role": "tourist",
                "session_id": session_id
            }
        )
        result3 = response3.json()
        print(f"用户: 这些景点有什么门票优惠吗？")
        print(f"助手: {result3['data']['reply'][:80]}...")

        # 查询会话信息
        print("\n--- 查询会话信息 ---")
        info_response = await client.get(f"{base_url}/api/v1/tourist/session/{session_id}")
        info = info_response.json()
        print(f"会话ID: {info['data']['session_id']}")
        print(f"消息数量: {info['data']['message_count']}")

        # 清空会话
        print("\n--- 清空会话 ---")
        await client.delete(f"{base_url}/api/v1/tourist/session/{session_id}")
        print("会话已清空")

        # 验证清空后对话（无历史）
        print("\n--- 清空后的对话（无上下文）---")
        response4 = await client.post(
            f"{base_url}/api/v1/tourist/chat",
            json={
                "message": "刚才我们聊了什么？",
                "role": "tourist",
                "session_id": session_id
            }
        )
        result4 = response4.json()
        print(f"用户: 刚才我们聊了什么？")
        print(f"助手: {result4['data']['reply'][:100]}...")

    print("\n测试完成！")


if __name__ == "__main__":
    asyncio.run(test_chat_with_session())
