"""
会话历史功能测试脚本
"""
import asyncio
from app.integrations import create_llm_client
from app.services.session_manager import get_session_manager


async def test_session_history():
    """测试会话历史功能"""

    print("=" * 60)
    print("会话历史功能测试")
    print("=" * 60)

    # 获取会话管理器
    session_mgr = get_session_manager()

    # 测试session_id
    session_id = "test_session_001"

    # 清空旧数据
    session_mgr.clear_session(session_id)

    # 初始化LLM客户端
    llm_client = create_llm_client(
        provider="zhipu",
        api_key="22d0afb573a040b1adc7930ec7738c61.1f4IETIQIem5wlIB",
        model="glm-4-flash"
    )

    print("\n--- 第1轮对话 ---")
    message1 = "你好，请简单介绍一下山西"

    # 第1次对话（无历史）
    response1 = await llm_client.chat_with_suggestions(
        message=message1,
        history=None
    )
    print(f"用户: {message1}")
    print(f"助手: {response1['reply'][:100]}...")

    # 保存到会话历史
    session_mgr.add_message(session_id, "user", message1)
    session_mgr.add_message(session_id, "assistant", response1['reply'])

    print("\n--- 第2轮对话 ---")
    message2 = "平遥古城有什么特色？"

    # 获取历史
    history = session_mgr.get_history(session_id)
    print(f"历史消息数: {len(history)}")

    # 第2次对话（带历史）
    response2 = await llm_client.chat_with_suggestions(
        message=message2,
        history=history
    )
    print(f"用户: {message2}")
    print(f"助手: {response2['reply'][:100]}...")

    # 保存到会话历史
    session_mgr.add_message(session_id, "user", message2)
    session_mgr.add_message(session_id, "assistant", response2['reply'])

    print("\n--- 第3轮对话 ---")
    message3 = "那太原呢？"

    # 获取历史
    history = session_mgr.get_history(session_id)
    print(f"历史消息数: {len(history)}")

    # 第3次对话（带历史）
    response3 = await llm_client.chat_with_suggestions(
        message=message3,
        history=history
    )
    print(f"用户: {message3}")
    print(f"助手: {response3['reply'][:100]}...")

    print("\n--- 会话信息 ---")
    info = session_mgr.get_session_info(session_id)
    print(f"会话ID: {info['session_id']}")
    print(f"消息数量: {info['message_count']}")
    print(f"创建时间: {info['created_at']}")
    print(f"最后更新: {info['last_updated']}")
    print(f"是否过期: {info['is_expired']}")

    print("\n--- 测试清空会话 ---")
    session_mgr.clear_session(session_id)
    info = session_mgr.get_session_info(session_id)
    print(f"清空后消息数量: {info['message_count']}")

    print("\n测试完成！")


if __name__ == "__main__":
    asyncio.run(test_session_history())
