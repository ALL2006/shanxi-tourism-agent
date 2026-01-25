"""测试LLM客户端初始化"""
import sys
from pathlib import Path

# 添加项目路径
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.config.settings import settings
from app.services.real_service import RealDataService

print("=" * 60)
print("LLM客户端初始化测试")
print("=" * 60)

print(f"\n[配置检查]")
print(f"LLM_PROVIDER: {settings.LLM_PROVIDER}")
print(f"LLM_API_KEY: {'已配置' if settings.LLM_API_KEY else '未配置'}")
print(f"LLM_MODEL: {settings.LLM_MODEL}")
print(f"LLM_API_URL: {settings.LLM_API_URL or '使用默认'}")

print(f"\n[初始化RealDataService]")
real_service = RealDataService()
print(f"source_type: {real_service.source_type}")
print(f"_llm_client: {real_service._llm_client}")

if real_service._llm_client is None:
    print("\n⚠ LLM客户端未初始化！将使用mock服务")
    print("可能原因：")
    print("1. LLM_API_KEY未配置或为空")
    print("2. 依赖包未安装（app.integrations）")
else:
    print(f"\n✓ LLM客户端已初始化")
    print(f"客户端类型: {type(real_service._llm_client)}")

print("\n" + "=" * 60)
