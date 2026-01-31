"""
和风天气API可用性测试
测试实时天气数据的获取
"""
import asyncio
import sys
sys.path.insert(0, '.')

from app.integrations.qweather_client import QWeatherClient, SHANXI_CITIES


async def test_qweather_api():
    """测试和风天气API"""

    print("=" * 60)
    print("和风天气API可用性测试")
    print("=" * 60)

    # 初始化客户端（会从settings读取API key）
    client = QWeatherClient()

    # 检查API key是否配置
    print(f"\n[配置检查]")
    print(f"API Base URL: {client.base_url}")
    print(f"API Key: {'{已配置}' if client.api_key else '{未配置}'}")
    print(f"API Key (前8位): {client.api_key[:8]}..." if client.api_key else "API Key: 未配置")

    if not client.api_key:
        print("\n[错误] 和风天气API密钥未配置，将使用模拟数据")
        return

    # 测试单个城市天气查询
    print(f"\n[测试1] 查询太原实时天气")
    print(f"Location ID: {SHANXI_CITIES['太原']}")

    try:
        taiyuan_weather = await client.get_city_weather(SHANXI_CITIES['太原'])
        print(f"结果: 成功")
        print(f"  - 天气状况: {taiyuan_weather.get('condition')}")
        print(f"  - 温度: {taiyuan_weather.get('temperature')}")
        print(f"  - 体感温度: {taiyuan_weather.get('feels_like')}")
        print(f"  - 湿度: {taiyuan_weather.get('humidity')}")
        print(f"  - 风向风力: {taiyuan_weather.get('wind_dir')} {taiyuan_weather.get('wind_scale')}")
        print(f"  - 气压: {taiyuan_weather.get('pressure')}")
        print(f"  - 能见度: {taiyuan_weather.get('visibility')}")
        print(f"  - 建议: {taiyuan_weather.get('tips')}")

        # 判断是否为模拟数据
        if taiyuan_weather.get('wind_dir') == '东南风' and taiyuan_weather.get('wind_scale') == '3级':
            print(f"  -> 数据来源: 模拟数据（API调用失败或未配置）")
        else:
            print(f"  -> 数据来源: 和风天气API")

    except Exception as e:
        print(f"结果: 失败 - {e}")

    # 测试多个城市天气查询
    print(f"\n[测试2] 查询山西主要城市天气")

    # 选择几个代表性城市
    test_cities = {
        "太原": SHANXI_CITIES['太原'],
        "大同": SHANXI_CITIES['大同'],
        "运城": SHANXI_CITIES['运城']
    }

    results = await client.get_cities_weather(test_cities)

    for city_name, weather in results.items():
        print(f"\n{city_name}:")
        print(f"  - 天气: {weather.get('condition')}, 温度: {weather.get('temperature')}")
        print(f"  - 风向: {weather.get('wind_dir')}, 风力: {weather.get('wind_scale')}")

    # 测试结果总结
    print(f"\n" + "=" * 60)
    print("[测试总结]")
    print("=" * 60)

    # 验证API是否真正工作
    is_using_mock = (taiyuan_weather.get('wind_dir') == '东南风' and
                     taiyuan_weather.get('wind_scale') == '3级' and
                     taiyuan_weather.get('pressure') == '1013 hPa')

    if is_using_mock:
        print("状态: 使用模拟数据")
        print("原因: API密钥未配置或API调用失败")
        print("建议: 请检查API密钥是否正确，或网络连接是否正常")
    else:
        print("状态: 和风天气API工作正常")
        print("API可用: 是")
        print("数据来源: 和风天气开发平台 (https://dev.qweather.com)")

    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_qweather_api())
