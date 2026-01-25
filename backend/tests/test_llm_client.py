"""
LLM客户端测试
"""
import pytest
import asyncio
from app.integrations import create_llm_client
from app.config.settings import settings


@pytest.mark.asyncio
async def test_llm_client_initialization():
    """测试LLM客户端初始化"""
    # 测试智谱AI客户端创建
    client = create_llm_client(
        provider="zhipu",
        api_key="test_key",
        model="glm-4-flash"
    )

    assert client.provider == "zhipu"
    assert client.model == "glm-4-flash"
    assert client.api_key == "test_key"


@pytest.mark.asyncio
async def test_real_service_chat():
    """测试真实服务的对话功能"""
    from app.services.real_service import RealDataService

    service = RealDataService()

    # 如果配置了API Key，测试真实LLM
    if settings.LLM_API_KEY:
        response = await service.chat("你好，请介绍一下山西")

        assert "reply" in response
        assert len(response["reply"]) > 0
        print(f"\nLLM回复: {response['reply']}")

        # 检查建议问题
        if "suggestions" in response:
            assert isinstance(response["suggestions"], list)
            print(f"建议问题: {response['suggestions']}")
    else:
        print("未配置LLM_API_KEY，跳过真实LLM测试")


# 简单的手动测试
async def manual_test_llm():
    """手动测试LLM对话"""
    from app.integrations import create_llm_client

    # 使用真实的API Key
    client = create_llm_client(
        provider="zhipu",
        api_key=settings.LLM_API_KEY,
        model=settings.LLM_MODEL or "glm-4-flash"
    )

    print("测试智谱AI对话...")
    print("-" * 50)

    # 测试问题列表
    test_questions = [
        "你好，请介绍一下山西",
        "平遥古城有什么好玩的？",
        "推荐一下山西美食",
        "帮我规划3天山西旅游路线"
    ]

    for question in test_questions:
        print(f"\n问题: {question}")
        response = await client.chat_with_suggestions(question)
        print(f"回复: {response['reply'][:200]}...")
        if response.get('suggestions'):
            print(f"建议问题: {response['suggestions']}")
        print("-" * 50)


if __name__ == "__main__":
    # 运行手动测试
    asyncio.run(manual_test_llm())
