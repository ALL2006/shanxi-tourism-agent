"""
Agent执行器
执行工具调用并聚合结果
"""
import logging
import asyncio
from typing import Dict, Any, Optional, List
from .planner import TaskPlanner, TaskPlan

logger = logging.getLogger(__name__)


class AgentExecutor:
    """
    Agent执行器

    负责执行工具调用序列并聚合结果
    可以使用LLM对结果进行综合
    """

    def __init__(self, llm_client=None):
        """
        初始化执行器

        Args:
            llm_client: LLM客户端（可选，用于结果综合）
        """
        self.logger = logging.getLogger(__name__)
        self.planner = TaskPlanner(llm_client)
        self.llm_client = llm_client
        self._load_tools()

    def _load_tools(self):
        """加载可用工具"""
        from app.agents.tools import get_all_tools
        self.tools = get_all_tools()

    async def execute(
        self,
        user_query: str,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        执行Agent任务

        Args:
            user_query: 用户的自然语言查询
            context: 对话上下文

        Returns:
            执行结果字典
        """
        self.logger.info(f"[执行器] 执行查询: {user_query[:50]}...")

        # 步骤1：生成计划
        plan = await self.planner.plan(user_query, context)

        if not plan.steps:
            return {
                "success": True,
                "message": "没有找到合适的工具来处理您的请求",
                "tools_used": [],
                "query": user_query
            }

        self.logger.info(f"[执行器] 执行计划: {len(plan.steps)} 个步骤")

        # 步骤2：执行计划
        results = []
        tools_used = []
        execution_context = context or {}

        for i, step in enumerate(plan.steps):
            self.logger.info(f"[执行器] 执行步骤 {i+1}/{len(plan.steps)}: {step['tool']}")

            try:
                # 获取工具
                tool = self.tools.get(step["tool"])
                if not tool:
                    results.append({
                        "tool": step["tool"],
                        "success": False,
                        "error": f"工具 '{step['tool']}' 不存在"
                    })
                    continue

                # 验证输入
                input_data = await tool.validate_input(step["parameters"])

                # 执行工具
                output = await tool.execute(input_data)

                # 存储结果
                result = {
                    "tool": step["tool"],
                    "success": output.success,
                    "data": output.data,
                    "error": output.error,
                    "execution_time": output.execution_time
                }
                results.append(result)

                if output.success:
                    tools_used.append(step["tool"])

                    # 更新执行上下文
                    if output.data:
                        execution_context[step["tool"]] = output.data

                # 更新计划状态
                plan.update_step_result(i, result)

            except Exception as e:
                self.logger.error(f"[执行器] 工具执行错误: {e}")
                results.append({
                    "tool": step["tool"],
                    "success": False,
                    "error": str(e)
                })

        # 步骤3：返回结果
        response = {
            "success": any(r["success"] for r in results),
            "query": user_query,
            "tools_used": tools_used,
            "results": results,
            "context": execution_context,
            "plan_reasoning": plan.reasoning
        }

        self.logger.info(f"[执行器] 执行完成: {len(tools_used)} 个工具成功")
        return response

    async def execute_with_llm(
        self,
        user_query: str,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        执行Agent任务并使用LLM综合结果

        Args:
            user_query: 用户的自然语言查询
            context: 对话上下文

        Returns:
            包含LLM综合回答的执行结果
        """
        # 执行工具
        execution_result = await self.execute(user_query, context)

        # 如果有工具成功执行且有LLM客户端，则综合结果
        if execution_result["success"] and self.llm_client and execution_result["tools_used"]:
            answer = await self._synthesize_answer(
                user_query,
                execution_result["results"],
                execution_result["context"]
            )
            execution_result["answer"] = answer

        # 如果没有工具执行成功，返回友好提示
        if not execution_result["success"]:
            execution_result["answer"] = "抱歉，我无法处理您的请求。请尝试换个说法或提供更多细节。"

        return execution_result

    async def _synthesize_answer(
        self,
        user_query: str,
        tool_results: List[Dict],
        context: Optional[Dict]
    ) -> str:
        """
        使用LLM综合工具结果生成最终回答

        Args:
            user_query: 用户问题
            tool_results: 工具执行结果列表
            context: 执行上下文

        Returns:
            综合后的回答
        """
        # 构建综合提示词
        results_summary = self._build_results_summary(tool_results)

        synthesis_prompt = f"""用户问题：{user_query}

工具调用结果：
{results_summary}

请基于以上工具调用结果，生成一个友好、准确的回答。
- 如果某些工具调用失败，请忽略它们
- 回答要自然流畅，不要提及"工具"、"API"等技术细节
- 提供实用建议和相关信息
- 用中文回答

回答："""

        try:
            response = await self.llm_client.chat(
                message=synthesis_prompt,
                temperature=0.7,
                max_tokens=1500
            )
            return response.get("reply", "抱歉，我无法生成回答。")
        except Exception as e:
            self.logger.error(f"[执行器] 回答综合失败: {e}")
            return self._fallback_synthesis(tool_results)

    def _build_results_summary(self, tool_results: List[Dict]) -> str:
        """构建工具结果摘要"""
        summary_parts = []

        for result in tool_results:
            if not result["success"]:
                continue

            tool_name = result["tool"]
            data = result.get("data", {})

            # 根据不同工具类型格式化结果
            if tool_name == "weather_tool":
                current = data.get("current", {})
                summary_parts.append(
                    f"- 天气信息：{data.get('city', '')}当前{current.get('condition', '')}，"
                    f"温度{current.get('temperature', '')}"
                )

            elif tool_name == "attraction_tool":
                attractions = data.get("attractions", [])
                if attractions:
                    names = [a.get("name", "") for a in attractions[:3]]
                    summary_parts.append(
                        f"- 景点推荐：{', '.join(names)}等{data.get('count', 0)}个景点"
                    )

            elif tool_name == "route_tool":
                overview = data.get("overview", "")
                days = data.get("days", 0)
                summary_parts.append(f"- 行程规划：{overview}（{days}天）")

            elif tool_name == "hotel_tool":
                count = data.get("count", 0)
                summary_parts.append(f"- 酒店推荐：找到{count}家酒店")

            elif tool_name == "knowledge_tool":
                count = data.get("count", 0)
                entity = data.get("entity", "")
                summary_parts.append(f"- 知识图谱：{entity}的相关知识（{count}条）")

            elif tool_name == "recommendation_tool":
                recommendations = data.get("recommendations", [])
                if recommendations:
                    names = [r.get("name", "") for r in recommendations[:3]]
                    summary_parts.append(f"- 智能推荐：{', '.join(names)}")

        return "\n".join(summary_parts) if summary_parts else "未获取到有效信息"

    def _fallback_synthesis(self, tool_results: List[Dict]) -> str:
        """回退方案：简单综合结果"""
        successful_results = [r for r in tool_results if r["success"]]

        if not successful_results:
            return "抱歉，处理您的请求时遇到了问题。"

        parts = []
        for result in successful_results:
            data = result.get("data", {})
            tool_name = result["tool"]

            if tool_name == "weather_tool":
                current = data.get("current", {})
                city = data.get("city", "")
                parts.append(f"{city}当前天气：{current.get('condition', '')}，温度{current.get('temperature', '')}")

            elif tool_name == "attraction_tool":
                attractions = data.get("attractions", [])
                if attractions:
                    parts.append(f"为您推荐以下景点：{', '.join([a['name'] for a in attractions[:3]])}")

            elif tool_name == "route_tool":
                overview = data.get("overview", "")
                parts.append(overview)

            elif tool_name == "hotel_tool":
                count = data.get("count", 0)
                parts.append(f"找到{count}家酒店可供选择")

            elif tool_name == "knowledge_tool":
                parts.append("已为您查询相关知识图谱")

            elif tool_name == "recommendation_tool":
                recommendations = data.get("recommendations", [])
                if recommendations:
                    parts.append(f"为您推荐：{', '.join([r['name'] for r in recommendations[:3]])}")

        return "\n\n".join(parts) if parts else "已处理您的请求。"
