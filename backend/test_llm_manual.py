"""
LLM API手动测试脚本
"""
import asyncio
import sys
from pathlib import Path

# 添加backend目录到Python路径
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.integrations import create_llm_client
from app.config.settings import settings


async def test_llm():
    """测试LLM对话"""
    print("=" * 60)
    print("智谱AI对话测试")
    print("=" * 60)

    # 检查API Key
    if not settings.LLM_API_KEY:
        print("错误: 未配置LLM_API_KEY")
        return

    print(f"Provider: {settings.LLM_PROVIDER}")
    print(f"Model: {settings.LLM_MODEL}")
    print(f"API Key: {settings.LLM_API_KEY[:20]}...")
    print("-" * 60)

    # 创建客户端
    client = create_llm_client(
        provider=settings.LLM_PROVIDER,
        api_key=settings.LLM_API_KEY,
        model=settings.LLM_MODEL
    )

    # 测试问题
    test_questions = [
        "你好，请简单介绍一下山西",
        "平遥古城有什么好玩的？"
    ]

    for i, question in enumerate(test_questions, 1):
        print(f"\n测试 {i}: {question}")
        print("-" * 60)

        try:
            response = await client.chat_with_suggestions(question)

            print(f"回复: {response['reply']}")
            if response.get('suggestions'):
                print(f"建议问题: {response['suggestions']}")

        except Exception as e:
            print(f"错误: {e}")

        print("-" * 60)

    print("\n测试完成!")


if __name__ == "__main__":
    asyncio.run(test_llm())
