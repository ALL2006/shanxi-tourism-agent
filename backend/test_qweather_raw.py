"""
和风天气API原始数据测试
显示完整的API响应数据
"""
import asyncio
import httpx
import json
from app.config.settings import settings


async def test_raw_api_response():
    """测试并显示API原始响应"""

    api_key = settings.QWEATHER_API_KEY
    base_url = "https://ky6apx77g5.re.qweatherapi.com"

    print("=" * 70)
    print("和风天气API - 原始数据测试")
    print("=" * 70)

    print(f"\n[API配置]")
    print(f"Base URL: {base_url}")
    print(f"API Key: {api_key[:12]}...{api_key[-4:]}")

    # 测试太原天气
    print(f"\n[请求] 太原实时天气")
    print(f"端点: /v7/weather/now")
    print(f"Location ID: 101010100 (太原)")

    async with httpx.AsyncClient(timeout=10.0) as client:
        url = f"{base_url}/v7/weather/now"
        params = {
            "location": "101010100",
            "key": api_key
        }

        response = await client.get(url, params=params)

        print(f"\n[HTTP响应]")
        print(f"状态码: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type')}")

        print(f"\n[原始响应Body]")
        data = response.json()
        print(json.dumps(data, ensure_ascii=False, indent=2))

        # 解析主要字段
        if data.get("code") == "200":
            print(f"\n[解析后的天气数据]")
            now = data.get("now", {})
            print(f"更新时间: {now.get('obsTime')}")
            print(f"温度: {now.get('temp')}°C")
            print(f"体感温度: {now.get('feelsLike')}°C")
            print(f"天气: {now.get('text')}")
            print(f"风向: {now.get('windDir')}")
            print(f"风力: {now.get('windScale')}级")
            print(f"风速: {now.get('windSpeed')} km/h")
            print(f"湿度: {now.get('humidity')}%")
            print(f"气压: {now.get('pressure')} hPa")
            print(f"能见度: {now.get('vis')} km")
            print(f"云量: {now.get('cloud')}")
        else:
            print(f"\n[错误] API返回错误码: {data.get('code')}")

    # 测试多个城市
    print(f"\n\n{'=' * 70}")
    print("[测试] 山西多个城市天气")
    print("=" * 70)

    cities = {
        "太原": "101010100",
        "大同": "101100201",
        "运城": "101101001"
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        for city_name, location_id in cities.items():
            url = f"{base_url}/v7/weather/now"
            params = {"location": location_id, "key": api_key}

            try:
                resp = await client.get(url, params=params)
                city_data = resp.json()

                if city_data.get("code") == "200":
                    now = city_data.get("now", {})
                    print(f"\n{city_name}:")
                    print(f"  {now.get('text')} | {now.get('temp')}°C | "
                          f"{now.get('windDir')} {now.get('windScale')}级 | "
                          f"湿度 {now.get('humidity')}%")
                else:
                    print(f"\n{city_name}: API错误 - {city_data.get('code')}")
            except Exception as e:
                print(f"\n{city_name}: 请求失败 - {e}")

    print(f"\n{'=' * 70}")


if __name__ == "__main__":
    asyncio.run(test_raw_api_response())
