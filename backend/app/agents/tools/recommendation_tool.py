"""
智能推荐工具
根据用户偏好推荐山西旅游景点和路线
"""
import logging
from typing import List, Optional
from pydantic import Field
from .base import BaseTool, ToolInput, ToolOutput
import time

logger = logging.getLogger(__name__)


class RecommendationToolInput(ToolInput):
    """推荐工具输入"""
    preferences: List[str] = Field(..., description="兴趣偏好列表，如：['文化', '美食', '自然景观']")
    current_location: Optional[str] = Field(None, description="当前位置/出发地")
    season: Optional[str] = Field(None, description="季节")
    group_type: Optional[str] = Field(None, description="出行类型：family, couple, friends, solo")
    limit: int = Field(5, description="推荐数量", ge=1, le=10)


class RecommendationTool(BaseTool):
    """智能推荐工具"""

    name = "recommendation_tool"
    description = "根据用户偏好推荐山西旅游景点、美食和路线"
    category = "recommendation"
    version = "1.0.0"

    def __init__(self):
        super().__init__()
        self._kg_service = None
        self._init_services()

    def _init_services(self):
        """初始化服务"""
        try:
            from app.services.knowledge_graph_service import get_knowledge_graph_service
            self._kg_service = get_knowledge_graph_service()
        except ImportError:
            self.logger.warning("知识图谱服务不可用")

    async def execute(self, input_data: RecommendationToolInput) -> ToolOutput:
        """执行推荐"""
        start_time = time.time()

        try:
            recommendations = []

            # 根据偏好生成推荐
            for pref in input_data.preferences:
                if pref in ["文化", "历史", "佛教", "晋商"]:
                    recommendations.extend(self._get_culture_recommendations(pref))
                elif pref in ["美食", "吃"]:
                    recommendations.extend(self._get_food_recommendations())
                elif pref in ["自然", "风景", "山水"]:
                    recommendations.extend(self._get_nature_recommendations())

            # 去重并限制数量
            unique_recs = []
            seen_ids = set()
            for rec in recommendations:
                if rec["id"] not in seen_ids:
                    seen_ids.add(rec["id"])
                    unique_recs.append(rec)

            return ToolOutput(
                success=True,
                data={
                    "recommendations": unique_recs[:input_data.limit],
                    "count": len(unique_recs[:input_data.limit]),
                    "preferences": input_data.preferences
                },
                execution_time=time.time() - start_time
            )

        except Exception as e:
            self.logger.error(f"推荐失败: {e}")
            return ToolOutput(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )

    def _get_culture_recommendations(self, pref: str) -> list:
        """获取文化类推荐"""
        culture_map = {
            "文化": [
                {"id": "jinci", "name": "晋祠", "city": "太原", "reason": "中国现存最早的皇家祭祀园林", "rating": 5},
                {"id": "pingyao_gucheng", "name": "平遥古城", "city": "平遥", "reason": "世界文化遗产，完整的明清县城", "rating": 5},
                {"id": "yungang_shiku", "name": "云冈石窟", "city": "大同", "reason": "中国四大石窟之一", "rating": 5}
            ],
            "历史": [
                {"id": "shanxi_bowuguan", "name": "山西博物院", "city": "太原", "reason": "了解山西历史文化最佳场所", "rating": 5},
                {"id": "risheng_chang", "name": "日升昌票号", "city": "平遥", "reason": "中国第一家票号", "rating": 5}
            ],
            "佛教": [
                {"id": "wutai_mountain", "name": "五台山", "city": "忻州", "reason": "中国四大佛教名山之首", "rating": 5},
                {"id": "yungang_shiku", "name": "云冈石窟", "city": "大同", "reason": "北魏佛教艺术巅峰", "rating": 5}
            ],
            "晋商": [
                {"id": "qiaojiadayuan", "name": "乔家大院", "city": "晋中", "reason": "晋商文化代表，北方民居明珠", "rating": 5},
                {"id": "wangjiadayuan", "name": "王家大院", "city": "晋中", "reason": "中国民居建筑艺术荟萃", "rating": 5}
            ]
        }
        return culture_map.get(pref, culture_map["文化"])

    def _get_food_recommendations(self) -> list:
        """获取美食推荐"""
        return [
            {"id": "dao_xiao_mian", "name": "刀削面", "city": "太原", "reason": "山西最著名的面食，中国五大面食之一", "type": "面食"},
            {"id": "pingyao_beef", "name": "平遥牛肉", "city": "平遥", "reason": "国家地理标志保护产品", "type": "特产"},
            {"id": "lao_chen_cu", "name": "山西老陈醋", "city": "太原", "reason": "中国四大名醋之首", "type": "特产"},
            {"id": "toutou", "name": "头脑", "city": "太原", "reason": "太原特色早点，滋补养身", "type": "特色"}
        ]

    def _get_nature_recommendations(self) -> list:
        """获取自然景观推荐"""
        return [
            {"id": "hukou_pubu", "name": "壶口瀑布", "city": "临汾", "reason": "中国第二大瀑布，黄色瀑布奇观", "rating": 5},
            {"id": "wutai_mountain", "name": "五台山", "city": "忻州", "reason": "自然风光与佛教文化完美结合", "rating": 5},
            {"id": "taihang_daxia", "name": "太行大峡谷", "city": "长治", "reason": "太行山水精华，雄奇险秀", "rating": 5}
        ]
