"""
行程规划提示词模板
用于生成旅游行程规划
"""
import logging
from typing import List, Optional
from .base import PromptTemplate, PromptVariables

logger = logging.getLogger(__name__)


class ItineraryVariables(PromptVariables):
    """行程规划变量"""
    days: int
    city: str
    preferences: List[str]
    budget: Optional[int] = None


class ItineraryPromptTemplate(PromptTemplate):
    """行程规划提示词模板"""

    name = "itinerary_template"
    description = "行程规划提示词模板"
    category = "itinerary"
    version = "1.0.0"
    variables_schema = ItineraryVariables

    def __init__(self):
        super().__init__()
        self._load_few_shot_examples()

    def build_system_prompt(self, **kwargs) -> str:
        """构建系统提示词"""
        return """你是山西旅游规划专家，拥有10年以上的山西旅游从业经验。你擅长根据游客需求生成详细、实用的山西旅游行程规划。

【规划原则】
1. 优先推荐符合用户偏好的景点
2. 合理安排路线，避免走回头路
3. 每天安排2个主要景点（上午、下午各1个）
4. 考虑景点开放时间和地理位置
5. 推荐当地特色美食
6. 住宿安排在当天行程结束的城市附近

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
        "duration": "游览时长",
        "tips": "游览建议"
      },
      "lunch": {
        "restaurant": "午餐推荐区域/餐厅",
        "specialty": "特色菜"
      },
      "afternoon": {
        "attraction": "下午景点名称",
        "description": "景点简介",
        "duration": "游览时长",
        "tips": "游览建议"
      },
      "dinner": {
        "restaurant": "晚餐推荐区域/餐厅",
        "specialty": "特色菜"
      },
      "accommodation": {
        "area": "住宿区域",
        "type": "住宿类型",
        "price_range": "价格区间"
      }
    }
  ],
  "tips": ["出行提示1", "出行提示2"],
  "budget": {
    "tickets": "门票预估",
    "accommodation": "住宿预估",
    "dining": "餐饮预估",
    "transportation": "交通预估"
  }
}
"""

    def build_user_prompt(self, **kwargs) -> str:
        """构建用户提示词"""
        days = kwargs.get("days", 3)
        city = kwargs.get("city", "太原")
        preferences = kwargs.get("preferences", ["文化", "美食"])
        budget = kwargs.get("budget")

        prompt = f"""请为我规划一个{days}天的山西旅游行程。

出发城市：{city}
兴趣偏好：{', '.join(preferences)}
"""

        if budget:
            prompt += f"预算：{budget}元\n"

        prompt += """
请生成详细的每日行程安排，包含上午景点、午餐、下午景点、晚餐、住宿建议和交通方式。返回纯JSON格式，不要包含其他说明文字。
"""

        # 添加Few-Shot示例
        few_shot = self.build_few_shot_section()
        if few_shot:
            prompt += "\n" + few_shot

        return prompt

    def _load_few_shot_examples(self):
        """加载Few-Shot示例"""
        self.few_shot_examples = [
            {
                "user": """请为我规划一个3天的山西旅游行程。

出发城市：太原
兴趣偏好：文化, 美食""",
                "assistant": """```json
{
  "days": 3,
  "overview": "从太原出发的3天山西文化美食之旅，深度体验晋商文化和古建筑艺术",
  "itinerary": [
    {
      "day": 1,
      "city": "太原",
      "route": "太原市区游览",
      "morning": {
        "attraction": "晋祠",
        "description": "中国现存最早的皇家祭祀园林，始建于北魏，有千年历史",
        "duration": "2-3小时",
        "tips": "建议请导游讲解，了解'三绝'（周柏、宋代彩塑、难老泉）"
      },
      "lunch": {
        "restaurant": "晋祠附近农家乐",
        "specialty": "刀削面、过油肉"
      },
      "afternoon": {
        "attraction": "山西博物院",
        "description": "了解山西历史文化最佳场所，藏品丰富",
        "duration": "2小时",
        "tips": "重点看'晋国霸业'、'民族熔炉'展厅"
      },
      "dinner": {
        "restaurant": "太原市区老字号餐厅",
        "specialty": "头脑（太原特色）、羊杂粉汤"
      },
      "accommodation": {
        "area": "太原市区五一广场附近",
        "type": "四星级酒店",
        "price_range": "300-500元/晚"
      }
    },
    {
      "day": 2,
      "city": "晋中",
      "route": "太原→平遥，约80公里，1小时车程",
      "morning": {
        "attraction": "乔家大院",
        "description": "清代晋商代表乔致庸的宅邸，'北方民居建筑明珠'",
        "duration": "2小时",
        "tips": "重点看砖雕、木雕、石雕，了解晋商文化"
      },
      "lunch": {
        "restaurant": "乔家大院附近",
        "specialty": "太谷饼、莜面栳栳栳"
      },
      "afternoon": {
        "attraction": "平遥古城",
        "description": "世界文化遗产，完整的明清县城风貌",
        "duration": "3-4小时",
        "tips": "参观古城墙、日升昌票号、县衙署"
      },
      "dinner": {
        "restaurant": "平遥古城内",
        "specialty": "平遥牛肉、长龙面"
      },
      "accommodation": {
        "area": "平遥古城内民俗客栈",
        "type": "民俗客栈",
        "price_range": "200-400元/晚"
      }
    },
    {
      "day": 3,
      "city": "平遥",
      "route": "平遥深度游",
      "morning": {
        "attraction": "平遥古城墙",
        "description": "周长6.4公里，可俯瞰全城",
        "duration": "1小时",
        "tips": "早上游客少，适合拍照"
      },
      "lunch": {
        "restaurant": "古城内",
        "specialty": "平遥碗托、平遥月饼"
      },
      "afternoon": {
        "attraction": "日升昌票号",
        "description": "中国第一家票号，'汇通天下'",
        "duration": "1.5小时",
        "tips": "了解古代银行业务和晋商智慧"
      },
      "dinner": {
        "restaurant": "平遥古城",
        "specialty": "告别晚宴：推荐'天元奎'老字号"
      },
      "accommodation": {
        "area": "无（行程结束）",
        "type": "无",
        "price_range": "无"
      }
    }
  ],
  "tips": [
    "建议提前预订平遥古城客栈，周末价格会上浮",
    "山西气候干燥，注意多喝水，准备润唇膏",
    "景区间距离较远，建议自驾或包车，公共交通不太方便",
    "春秋季注意保暖，山区温差大，带件外套"
  ],
  "budget": {
    "tickets": "450元（晋祠80+山西博物院免费+乔家大院115+平遥古城125+日升昌50）",
    "accommodation": "600元（2晚，平遥客栈200-400元/晚）",
    "dining": "450元（3天，平均150元/天）",
    "transportation": "300元（太原-平遥往返包车）"
  }
}
```"""
            }
        ]
