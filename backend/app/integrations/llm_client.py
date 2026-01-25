"""
LLM API客户端
支持多厂商LLM服务接入
"""
import json
import asyncio
from typing import Optional, Literal
from enum import Enum
import logging

import httpx
from app.config.settings import settings

logger = logging.getLogger(__name__)


class LLMProvider(str, Enum):
    """LLM服务提供商"""
    ZHIPU = "zhipu"          # 智谱AI (GLM-4)
    OPENAI = "openai"        # OpenAI (GPT-4)
    DASHSCOPE = "dashscope"  # 阿里云灵积 (通义千问)
    QIANFAN = "qianfan"      # 百度千帆 (文心一言)
    HUNYUAN = "hunyuan"      # 腾讯混元
    DOUBAO = "doubao"        # 字节豆包


class LLMClient:
    """
    LLM API客户端
    支持多厂商LLM服务
    """

    def __init__(
        self,
        provider: LLMProvider = LLMProvider.ZHIPU,
        api_key: str = "",
        model: str = "",
        base_url: str = ""
    ):
        """
        初始化LLM客户端

        Args:
            provider: LLM服务提供商
            api_key: API密钥
            model: 模型名称
            base_url: API基础URL
        """
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

        # 配置各厂商默认参数
        self._configure_provider()

    def _configure_provider(self):
        """配置各厂商参数"""
        if self.provider == LLMProvider.ZHIPU:
            # 智谱AI (GLM-4)
            self.base_url = self.base_url or "https://open.bigmodel.cn/api/paas/v4"
            self.model = self.model or "glm-4-flash"
            self.timeout = 60.0

        elif self.provider == LLMProvider.OPENAI:
            # OpenAI
            self.base_url = self.base_url or "https://api.openai.com/v1"
            self.model = self.model or "gpt-3.5-turbo"
            self.timeout = 60.0

        elif self.provider == LLMProvider.DASHSCOPE:
            # 阿里云灵积 (通义千问)
            self.base_url = self.base_url or "https://dashscope.aliyuncs.com/compatible-mode/v1"
            self.model = self.model or "qwen-turbo"
            self.timeout = 60.0

        elif self.provider == LLMProvider.QIANFAN:
            # 百度千帆 (文心一言)
            self.base_url = self.base_url or "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat"
            self.model = self.model or "ernie-bot-turbo"
            self.timeout = 60.0

        elif self.provider == LLMProvider.HUNYUAN:
            # 腾讯混元
            self.base_url = self.base_url or "https://hunyuan.tencentcloudapi.com/v1"
            self.model = self.model or "hunyuan-lite"
            self.timeout = 60.0

        elif self.provider == LLMProvider.DOUBAO:
            # 字节豆包
            self.base_url = self.base_url or "https://ark.cn-beijing.volces.com/api/v3"
            self.model = self.model or "ep-20241230123456-abcde"
            self.timeout = 60.0

    async def chat(
        self,
        message: str,
        system_prompt: Optional[str] = None,
        history: Optional[list[dict]] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> dict:
        """
        发送对话请求

        Args:
            message: 用户消息
            system_prompt: 系统提示词
            history: 历史对话记录
            temperature: 温度参数 (0-1)
            max_tokens: 最大生成token数

        Returns:
            dict: 包含回复内容的字典
            {
                "reply": "AI回复内容",
                "model": "使用的模型",
                "usage": {...}
            }
        """
        # 构建消息列表
        messages = []

        # 添加系统提示词
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        else:
            messages.append({
                "role": "system",
                "content": self._get_default_system_prompt()
            })

        # 添加历史记录
        if history:
            messages.extend(history)

        # 添加当前消息
        messages.append({"role": "user", "content": message})

        # 调试日志：打印完整的消息列表
        logger.info(f"[DEBUG] LLM Request - Total messages: {len(messages)}")
        for i, msg in enumerate(messages):
            role = msg.get("role", "unknown")
            content = msg.get("content", "")[:100]
            logger.info(f"[DEBUG] Message {i+1} [{role}]: {content}")

        try:
            # 发送请求
            response = await self._send_request(
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            return response

        except Exception as e:
            # 返回错误信息
            return {
                "reply": f"抱歉，我遇到了一些问题：{str(e)}",
                "error": str(e),
                "model": self.model
            }

    async def _send_request(
        self,
        messages: list[dict],
        temperature: float,
        max_tokens: int
    ) -> dict:
        """发送API请求"""
        headers = {
            "Content-Type": "application/json"
        }

        # 根据不同厂商设置Authorization
        if self.provider == LLMProvider.ZHIPU:
            headers["Authorization"] = f"Bearer {self.api_key}"
        elif self.provider == LLMProvider.OPENAI:
            headers["Authorization"] = f"Bearer {self.api_key}"
        elif self.provider == LLMProvider.DASHSCOPE:
            headers["Authorization"] = f"Bearer {self.api_key}"
        elif self.provider == LLMProvider.QIANFAN:
            # 百度千帆使用access_token
            headers["Authorization"] = f"Bearer {self.api_key}"
        else:
            headers["Authorization"] = f"Bearer {self.api_key}"

        # 请求体
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        # 发送HTTP请求
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            url = f"{self.base_url}/chat/completions"

            # 百度千帆特殊处理
            if self.provider == LLMProvider.QIANFAN:
                url = self.base_url
                payload["messages"] = messages

            response = await client.post(
                url,
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            data = response.json()

        # 解析响应
        return self._parse_response(data)

    def _parse_response(self, data: dict) -> dict:
        """解析API响应"""
        try:
            # OpenAI兼容格式
            reply = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})

            return {
                "reply": reply,
                "model": data.get("model", self.model),
                "usage": {
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "total_tokens": usage.get("total_tokens", 0)
                }
            }
        except (KeyError, IndexError) as e:
            # 兼容其他格式
            if "result" in data:
                # 百度千帆格式
                return {
                    "reply": data["result"],
                    "model": self.model,
                    "usage": {}
                }
            else:
                raise ValueError(f"无法解析API响应: {e}")

    def _get_default_system_prompt(self) -> str:
        """获取默认系统提示词"""
        return """你是山西文旅智能助手，专门为游客提供山西旅游咨询服务。

你的主要职责：
1. 回答关于山西景点、美食、住宿、交通等问题
2. 提供行程规划建议
3. 介绍山西的历史文化和风土人情
4. 提供实用的旅游建议和注意事项

回答要求：
- 友好热情，专业准确
- 信息详实，有针对性
- 可以主动推荐相关内容
- 适当表达情感，让游客感受到山西的魅力

山西主要景点：平遥古城、五台山、云冈石窟、晋祠、乔家大院、北岳恒山等。
山西特色美食：刀削面、平遥牛肉、太谷饼、莜面栲栳栳、老陈醋等。
"""

    async def plan_itinerary(
        self,
        days: int,
        city: str,
        preferences: list
    ) -> dict:
        """
        生成行程规划

        Args:
            days: 游玩天数
            city: 出发城市
            preferences: 兴趣偏好列表

        Returns:
            dict: 行程规划结果，包含每日详细安排
        """
        system_prompt = """你是山西旅游规划专家，拥有10年以上的山西旅游从业经验。

你需要根据用户需求生成详细的山西旅游行程规划。

【输出要求】
必须返回纯JSON格式，不要包含任何其他文字说明。JSON格式如下：
{
  "days": 天数,
  "overview": "行程概览（一句话总结）",
  "itinerary": [
    {
      "day": 第几天,
      "city": "当天主要城市",
      "route": "路线说明（如：太原→晋中，约80公里，1小时车程）",
      "morning": {
        "attraction": "上午景点名称",
        "description": "景点简介（1-2句话）",
        "duration": "游览时长（如：2-3小时）",
        "tips": "游览建议"
      },
      "lunch": {
        "restaurant": "午餐推荐区域/餐厅",
        "specialty": "特色菜"
      },
      "afternoon": {
        "attraction": "下午景点名称",
        "description": "景点简介（1-2句话）",
        "duration": "游览时长",
        "tips": "游览建议"
      },
      "dinner": {
        "restaurant": "晚餐推荐区域/餐厅",
        "specialty": "特色菜"
      },
      "accommodation": {
        "area": "住宿区域",
        "type": "住宿类型（如：民俗客栈、星级酒店）",
        "price_range": "价格区间（如：200-400元/晚）"
      },
      "transportation": {
        "method": "交通方式",
        "distance": "距离",
        "time": "用时"
      }
    }
  ],
  "tips": ["出行提示1", "出行提示2", "出行提示3"],
  "budget": {
    "tickets": "门票预估（如：600元）",
    "accommodation": "住宿预估（如：400元）",
    "dining": "餐饮预估（如：300元）",
    "transportation": "交通预估（如：200元）"
  }
}

【规划原则】
1. 优先推荐符合用户偏好的景点
2. 合理安排路线，避免走回头路
3. 每天安排2个主要景点（上午、下午各1个）
4. 考虑景点开放时间和地理位置
5. 推荐当地特色美食
6. 住宿安排在当天行程结束的城市附近

【山西主要景点】
- 太原：晋祠、山西博物院、双塔寺、蒙山大佛、太原古县城
- 大同：云冈石窟、悬空寺、华严寺、善化寺、九龙壁
- 晋中：平遥古城、乔家大院、王家大院、绵山、张壁古堡
- 忻州：五台山、芦芽山、老牛湾、代县古城
- 运城：关帝庙、永乐宫、鹳雀楼、普救寺、李家大院
- 临汾：壶口瀑布、洪洞大槐树、尧庙、广胜寺
- 晋城：皇城相府、珏山、王莽岭、蟒河、司徒小镇
- 长治：太行山大峡谷、通天峡、黄崖洞、八路军太行纪念馆
- 朔州：应县木塔、杀虎口、崇福寺、广武汉墓群
- 阳泉：娘子关、藏山、翠枫山、关王庙
- 吕梁：碛口古镇、庞泉沟、北武当山、杏花村

【山西特色美食】
- 刀削面、剔尖、擦尖、莜面栲栳栳
- 平遥牛肉、太谷饼、山西老陈醋
- 头脑（太原特色）、过油肉、碗托
- 浑源凉粉、大同兔头、羊杂粉汤
"""

        user_message = f"""请为我规划一个{days}天的山西旅游行程。

出发城市：{city}
兴趣偏好：{', '.join(preferences)}

请生成详细的每日行程安排，包含上午景点、午餐、下午景点、晚餐、住宿建议和交通方式。
返回纯JSON格式，不要包含其他说明文字。"""

        try:
            response = await self.chat(
                message=user_message,
                system_prompt=system_prompt,
                temperature=0.8,
                max_tokens=3000
            )

            # 解析AI返回的JSON
            import json
            reply = response.get("reply", "")

            # 尝试提取JSON内容
            json_start = reply.find("{")
            json_end = reply.rfind("}") + 1

            if json_start >= 0 and json_end > json_start:
                json_str = reply[json_start:json_end]
                itinerary_data = json.loads(json_str)

                # 兼容 plans 和 itinerary 两种字段名
                daily_plans = itinerary_data.get("itinerary") or itinerary_data.get("plans", [])

                return {
                    "days": itinerary_data.get("days", days),
                    "overview": itinerary_data.get("overview"),
                    "itinerary": daily_plans,  # 统一使用 itinerary 字段
                    "tips": itinerary_data.get("tips", []),
                    "budget": itinerary_data.get("budget")
                }
            else:
                # JSON解析失败，返回错误
                raise ValueError("无法从AI回复中提取JSON数据")

        except Exception as e:
            logger.error(f"[DEBUG] Plan itinerary failed: {str(e)}")
            # 返回fallback数据
            return await self._get_fallback_itinerary(days, city, preferences)

    async def _get_fallback_itinerary(self, days: int, city: str, preferences: list) -> dict:
        """获取备用行程数据（当AI调用失败时）"""
        plans = []
        for day in range(1, days + 1):
            plans.append({
                "day": day,
                "city": city if day == 1 else "晋中",
                "route": f"{city} → 晋中" if day == 1 else "晋中周边",
                "morning": {
                    "attraction": "晋祠" if day == 1 else "平遥古城",
                    "description": "山西著名景点，历史悠久",
                    "duration": "2-3小时",
                    "tips": "建议请导游讲解"
                },
                "lunch": {
                    "restaurant": "景区附近餐厅",
                    "specialty": "刀削面、过油肉"
                },
                "afternoon": {
                    "attraction": "乔家大院" if day == 1 else "平遥古城墙",
                    "description": "清代民居建筑群" if day == 1 else "世界文化遗产",
                    "duration": "2小时",
                    "tips": "重点看建筑装饰"
                },
                "dinner": {
                    "restaurant": "平遥古城内",
                    "specialty": "平遥牛肉、长龙面"
                },
                "accommodation": {
                    "area": "平遥古城内",
                    "type": "民俗客栈",
                    "price_range": "200-400元/晚"
                },
                "transportation": {
                    "method": "自驾/包车",
                    "distance": "约80公里" if day == 1 else "景区内步行",
                    "time": "约1小时" if day == 1 else "步行"
                }
            })

        return {
            "days": days,
            "overview": f"从{city}出发的{days}天山西文化之旅，体验古建筑、历史文化和美食。",
            "itinerary": plans,  # 修复：统一为 itinerary 字段
            "tips": [
                "建议提前预订门票和住宿",
                "山西气候干燥，注意补水",
                "景区间距离较远，建议自驾或包车",
                "春秋季注意保暖，山区温差大"
            ],
            "budget": {
                "tickets": f"{days * 150}元",
                "accommodation": f"{days * 200}元",
                "dining": f"{days * 150}元",
                "transportation": f"{days * 100}元"
            }
        }

    async def chat_with_suggestions(
        self,
        message: str,
        history: Optional[list[dict]] = None
    ) -> dict:
        """
        带建议问题的对话

        Args:
            message: 用户消息
            history: 历史对话记录

        Returns:
            dict: 包含回复和建议问题
            {
                "reply": "AI回复内容",
                "suggestions": ["建议问题1", "建议问题2", ...]
            }
        """
        # 获取AI回复
        response = await self.chat(message, history=history)

        # 根据对话内容生成建议问题
        suggestions = self._generate_suggestions(message, response["reply"])

        return {
            "reply": response["reply"],
            "suggestions": suggestions
        }

    def _generate_suggestions(self, user_message: str, ai_reply: str) -> list[str]:
        """根据对话内容生成建议问题"""
        # 简单规则生成建议问题
        suggestions = []

        # 根据用户消息匹配
        if any(word in user_message for word in ["平遥", "古城"]):
            suggestions.extend([
                "平遥古城门票价格",
                "平遥住宿推荐",
                "平遥美食攻略"
            ])
        elif any(word in user_message for word in ["五台山", "佛教"]):
            suggestions.extend([
                "五台山朝台攻略",
                "五台山交通方式",
                "五台山住宿建议"
            ])
        elif any(word in user_message for word in ["云冈", "石窟", "大同"]):
            suggestions.extend([
                "云冈石窟游览路线",
                "大同其他景点",
                "石窟开放时间"
            ])
        elif any(word in user_message for word in ["美食", "吃", "小吃"]):
            suggestions.extend([
                "平遥必吃美食",
                "太原特色餐厅",
                "山西面食推荐"
            ])
        elif any(word in user_message for word in ["规划", "行程", "路线"]):
            suggestions.extend([
                "推荐3日游路线",
                "晋北5日深度游",
                "家庭游路线推荐"
            ])
        elif any(word in user_message for word in ["住宿", "酒店", "住"]):
            suggestions.extend([
                "平遥民宿推荐",
                "太原酒店推荐",
                "五台山住宿"
            ])
        elif any(word in user_message for word in ["交通", "怎么去", "路线"]):
            suggestions.extend([
                "太原到平遥交通",
                "五台山交通攻略",
                "山西自驾路线"
            ])
        elif any(word in user_message for word in ["门票", "价格", "多少钱"]):
            suggestions.extend([
                "学生优惠政策",
                "套票信息",
                "免费景点"
            ])
        else:
            # 默认建议
            suggestions = [
                "推荐必去景点",
                "帮我规划行程",
                "美食攻略",
                "交通指南"
            ]

        return suggestions[:4]  # 返回最多4个建议


def create_llm_client(
    provider: str = "zhipu",
    api_key: str = "",
    model: str = "",
    base_url: str = ""
) -> LLMClient:
    """
    创建LLM客户端工厂函数

    Args:
        provider: 服务提供商名称
        api_key: API密钥
        model: 模型名称
        base_url: API基础URL

    Returns:
        LLMClient实例
    """
    provider_map = {
        "zhipu": LLMProvider.ZHIPU,
        "openai": LLMProvider.OPENAI,
        "dashscope": LLMProvider.DASHSCOPE,
        "qianfan": LLMProvider.QIANFAN,
        "hunyuan": LLMProvider.HUNYUAN,
        "doubao": LLMProvider.DOUBAO
    }

    provider_enum = provider_map.get(provider.lower(), LLMProvider.ZHIPU)

    return LLMClient(
        provider=provider_enum,
        api_key=api_key,
        model=model,
        base_url=base_url
    )
