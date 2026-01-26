"""
任务规划器
将用户查询分解为工具执行序列
"""
import logging
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class TaskPlan:
    """任务执行计划"""
    steps: List[Dict[str, Any]] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    reasoning: str = ""

    def add_step(self, tool_name: str, parameters: Dict[str, Any], description: str = "") -> None:
        """添加执行步骤"""
        self.steps.append({
            "tool": tool_name,
            "parameters": parameters,
            "description": description,
            "completed": False,
            "result": None
        })

    def get_next_step(self) -> Optional[Dict[str, Any]]:
        """获取下一个未完成的步骤"""
        for step in self.steps:
            if not step["completed"]:
                return step
        return None

    def update_step_result(self, index: int, result: Any) -> None:
        """更新步骤结果"""
        if 0 <= index < len(self.steps):
            self.steps[index]["result"] = result
            self.steps[index]["completed"] = True

    def has_more_steps(self) -> bool:
        """是否还有未完成的步骤"""
        return any(not step["completed"] for step in self.steps)

    def __len__(self) -> int:
        return len(self.steps)


class TaskPlanner:
    """
    任务规划器

    将用户查询分解为工具调用序列
    支持基于规则的规划和基于LLM的规划
    """

    def __init__(self, llm_client=None):
        """
        初始化规划器

        Args:
            llm_client: LLM客户端（可选，用于AI规划）
        """
        self.logger = logging.getLogger(__name__)
        self.llm_client = llm_client
        self._load_tools()

    def _load_tools(self):
        """加载可用工具"""
        from app.agents.tools import get_all_tools
        self.available_tools = get_all_tools()
        self.tool_metadata = {
            tool.name: tool.get_metadata()
            for tool in self.available_tools.values()
        }

    async def plan(self, user_query: str, context: Optional[Dict] = None) -> TaskPlan:
        """
        将用户查询分解为执行计划

        Args:
            user_query: 用户的自然语言查询
            context: 对话上下文

        Returns:
            TaskPlan: 执行计划
        """
        self.logger.info(f"[规划器] 规划查询: {user_query[:50]}...")

        # 尝试使用LLM规划，失败则使用规则规划
        if self.llm_client:
            try:
                plan = await self._ai_plan(user_query, context)
                if plan.steps:
                    return plan
            except Exception as e:
                self.logger.warning(f"[规划器] AI规划失败: {e}，使用规则规划")

        # 规则规划（回退方案）
        plan = await self._rule_based_plan(user_query, context)
        self.logger.info(f"[规划器] 生成计划: {len(plan.steps)} 个步骤")
        return plan

    async def _ai_plan(self, user_query: str, context: Optional[Dict]) -> TaskPlan:
        """使用LLM生成执行计划"""
        # 构建工具描述
        tool_descriptions = "\n".join([
            f"- {name}: {meta['description']}"
            for name, meta in self.tool_metadata.items()
        ])

        planning_prompt = f"""你是任务规划专家，需要将用户请求分解为工具调用序列。

可用工具：
{tool_descriptions}

用户请求：{user_query}

请生成执行计划，返回JSON格式：
{{
  "reasoning": "规划理由",
  "steps": [
    {{
      "tool": "tool_name",
      "parameters": {{"param": "value"}},
      "description": "步骤说明"
    }}
  ]
}}

只返回JSON，不要有其他文字。"""

        try:
            response = await self.llm_client.chat(
                message=planning_prompt,
                temperature=0.3
            )

            # 解析LLM响应
            import json
            reply = response.get("reply", "")

            # 尝试提取JSON
            json_start = reply.find("{")
            json_end = reply.rfind("}") + 1

            if json_start >= 0 and json_end > json_start:
                json_str = reply[json_start:json_end]
                plan_data = json.loads(json_str)

                plan = TaskPlan()
                plan.reasoning = plan_data.get("reasoning", "")

                for step_data in plan_data.get("steps", []):
                    # 验证工具是否存在
                    if step_data["tool"] in self.available_tools:
                        plan.add_step(
                            tool_name=step_data["tool"],
                            parameters=step_data.get("parameters", {}),
                            description=step_data.get("description", "")
                        )

                return plan

        except Exception as e:
            self.logger.error(f"[规划器] AI规划解析失败: {e}")

        # 返回空计划，触发规则规划
        return TaskPlan()

    async def _rule_based_plan(self, user_query: str, context: Optional[Dict]) -> TaskPlan:
        """基于规则的任务规划"""
        plan = TaskPlan()
        plan.reasoning = "基于规则匹配生成计划"
        query_lower = user_query.lower()

        # 1. 天气查询
        if self._match_keywords(query_lower, ["天气", "气温", "下雨", "温度", "雪", "风"]):
            city = self._extract_city(user_query)
            plan.add_step(
                tool_name="weather_tool",
                parameters={
                    "city": city,
                    "include_forecast": True,
                    "days": 3
                },
                description=f"查询{city}天气"
            )

        # 2. 景点搜索
        if self._match_keywords(query_lower, ["景点", "景区", "游玩", "参观", "去哪"]):
            city = self._extract_city(user_query)
            search_query = self._extract_search_query(user_query)
            params = {"city": city, "limit": 10}
            if search_query:
                params["search_query"] = search_query

            plan.add_step(
                tool_name="attraction_tool",
                parameters=params,
                description=f"搜索{city}景点"
            )

        # 3. 行程规划
        if self._match_keywords(query_lower, ["规划", "行程", "路线", "几天", "安排"]):
            days = self._extract_days(user_query)
            city = self._extract_city(user_query) or "太原"
            preferences = self._extract_preferences(user_query)

            plan.add_step(
                tool_name="route_tool",
                parameters={
                    "days": days,
                    "city": city,
                    "preferences": preferences
                },
                description=f"规划{days}天行程"
            )

        # 4. 酒店预订
        if self._match_keywords(query_lower, ["酒店", "住宿", "住", "宾馆"]):
            city = self._extract_city(user_query)
            plan.add_step(
                tool_name="hotel_tool",
                parameters={
                    "city": city,
                    "guests": 2
                },
                description=f"搜索{city}酒店"
            )

        # 5. 知识图谱查询
        if self._match_keywords(query_lower, ["关系", "相关", "附近", "相连", "之间"]):
            entity = self._extract_entity(user_query)
            if entity:
                plan.add_step(
                    tool_name="knowledge_tool",
                    parameters={
                        "entity": entity,
                        "query_type": "neighbors",
                        "depth": 2
                    },
                    description=f"查询{entity}相关知识"
                )

        # 6. 推荐
        if self._match_keywords(query_lower, ["推荐", "建议", "去哪好", "什么好玩"]):
            preferences = self._extract_preferences(user_query)
            current_location = self._extract_city(user_query)

            plan.add_step(
                tool_name="recommendation_tool",
                parameters={
                    "preferences": preferences,
                    "current_location": current_location,
                    "limit": 5
                },
                description="生成推荐"
            )

        return plan

    def _match_keywords(self, text: str, keywords: List[str]) -> bool:
        """匹配关键词"""
        return any(keyword in text for keyword in keywords)

    def _extract_city(self, query: str) -> str:
        """提取城市名称"""
        cities = [
            "太原", "大同", "平遥", "晋中", "忻州", "运城", "临汾",
            "晋城", "长治", "朔州", "阳泉", "吕梁"
        ]
        for city in cities:
            if city in query:
                return city
        return "太原"  # 默认

    def _extract_days(self, query: str) -> int:
        """提取天数"""
        match = re.search(r'(\d+)\s*[天日]', query)
        if match:
            return int(match.group(1))

        # 检查文字描述
        if "两" in query or "2" in query:
            return 2
        if "三" in query or "3" in query:
            return 3
        if "四" in query or "4" in query:
            return 4
        if "五" in query or "5" in query:
            return 5

        return 3  # 默认3天

    def _extract_preferences(self, query: str) -> List[str]:
        """提取兴趣偏好"""
        preferences = []

        pref_map = {
            "文化": ["文化", "历史", "古迹", "寺庙", "佛教"],
            "美食": ["美食", "吃", "特色菜", "小吃", "美食"],
            "自然": ["自然", "风景", "山水", "风光", "景观"],
            "佛教": ["佛教", "寺庙", "拜佛", "烧香"],
            "晋商": ["晋商", "商人", "票号", "大院"]
        }

        for pref, keywords in pref_map.items():
            if any(keyword in query for keyword in keywords):
                preferences.append(pref)

        return preferences or ["文化", "美食"]

    def _extract_search_query(self, query: str) -> Optional[str]:
        """提取搜索关键词"""
        # 简单提取景点名称
        attractions = [
            "五台山", "平遥古城", "云冈石窟", "晋祠", "乔家大院",
            "壶口瀑布", "悬空寺", "山西博物院", "双塔寺"
        ]
        for attraction in attractions:
            if attraction in query:
                return attraction
        return None

    def _extract_entity(self, query: str) -> Optional[str]:
        """提取实体名称"""
        entities = [
            "五台山", "平遥古城", "云冈石窟", "晋祠", "乔家大院",
            "壶口瀑布", "大同", "太原", "平遥", "晋中"
        ]
        for entity in entities:
            if entity in query:
                return entity
        return None
