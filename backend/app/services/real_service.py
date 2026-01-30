"""
真实数据服务（预留接口）
用于接入真实数据源
"""
from typing import Optional, List, Dict, Any
from datetime import date
import logging
from .base_service import DataServiceBase
from .mock_service import MockDataService
from app.config.settings import settings

logger = logging.getLogger(__name__)


class RealDataService(DataServiceBase):
    """
    真实数据服务实现

    注意：LLM对话已接入真实API，其他服务暂时fallback到mock
    """

    def __init__(self):
        super().__init__()
        self.source_type = "real"
        # 使用mock服务作为fallback
        self._fallback = MockDataService()

        # 初始化组件（直接初始化需要的组件）
        from .mock_service import TimeAwareGenerator, DynamicDataGenerator
        self.time_gen = TimeAwareGenerator()
        self.dynamic_gen = DynamicDataGenerator(self.time_gen)

        # 初始化LLM客户端
        self._llm_client = None
        self._init_llm_client()

        # 初始化酒店预订客户端
        self._booking_client = None
        self._init_booking_client()

        # 初始化天气预警服务
        self._weather_alert_service = None
        self._init_weather_alert_service()

        # ========== 阶段二：初始化Agent系统 ==========
        self._agent_executor = None
        self._init_agent_executor()

        # ========== 阶段二：初始化提示词构建器 ==========
        self._prompt_builder = None
        self._init_prompt_builder()

        # TODO: 初始化其他真实API客户端
        # self.weather_api = WeatherAPI()
        # self.attraction_api = AttractionAPI()
        # self.database = Database()

    def _init_llm_client(self):
        """初始化LLM客户端"""
        if not settings.LLM_API_KEY:
            # 未配置API Key，使用mock服务
            return

        try:
            from app.integrations import create_llm_client

            self._llm_client = create_llm_client(
                provider=settings.LLM_PROVIDER,
                api_key=settings.LLM_API_KEY,
                model=settings.LLM_MODEL,
                base_url=settings.LLM_API_URL
            )
        except ImportError:
            # 依赖未安装，使用mock服务
            self._llm_client = None

    def _init_booking_client(self):
        """初始化酒店预订客户端"""
        try:
            from app.integrations.booking_client import create_booking_client
            self._booking_client = create_booking_client()
            logger.info("Booking client initialized successfully")
        except ImportError:
            logger.warning("Booking client not available")
            self._booking_client = None

    def _init_weather_alert_service(self):
        """初始化天气预警服务"""
        try:
            from app.services.weather_alert_service import create_weather_alert_service
            self._weather_alert_service = create_weather_alert_service()
            logger.info("Weather alert service initialized successfully")
        except ImportError:
            logger.warning("Weather alert service not available")
            self._weather_alert_service = None

    def _init_agent_executor(self):
        """初始化Agent执行器"""
        if not settings.AGENT_ENABLED:
            return

        if not self._llm_client:
            logger.warning("Agent执行器需要LLM客户端，跳过初始化")
            return

        try:
            from app.agents import AgentExecutor
            self._agent_executor = AgentExecutor(llm_client=self._llm_client)
            logger.info("Agent执行器初始化成功")
        except ImportError:
            logger.warning("Agent执行器初始化失败：导入错误")

    def _init_prompt_builder(self):
        """初始化提示词构建器"""
        try:
            from app.prompts import get_prompt_builder
            self._prompt_builder = get_prompt_builder()
            logger.info("提示词构建器初始化成功")
        except ImportError:
            logger.warning("提示词构建器初始化失败")

    # ========== 游客端接口 ==========

    async def get_attractions(
        self,
        city: Optional[str] = None,
        tags: Optional[list] = None,
        limit: int = 20
    ) -> list:
        """
        获取景点列表

        TODO: 接入真实景点数据API
        - 从数据库或API获取景点信息
        - 实现城市、标签筛选逻辑
        - 添加实时客流数据
        """
        # 当前返回模拟数据
        return await self._fallback.get_attractions(city, tags, limit)

    async def get_attraction_detail(self, attraction_id: str) -> Optional[dict]:
        """
        获取景点详情

        TODO: 接入真实景点详情API
        """
        return await self._fallback.get_attraction_detail(attraction_id)

    async def plan_itinerary(
        self,
        days: int,
        city: str,
        preferences: list,
        budget: Optional[int] = None
    ) -> dict:
        """
        生成行程规划（使用LLM API）
        """
        # 如果LLM客户端未初始化，使用fallback
        if self._llm_client is None:
            logger.warning(f"LLM client not initialized, using fallback for itinerary planning")
            return await self._fallback.plan_itinerary(days, city, preferences, budget)

        try:
            # 将preferences字符串转换为列表
            if isinstance(preferences, str):
                pref_list = [p.strip() for p in preferences.split(',') if p.strip()]
            else:
                pref_list = preferences

            # 调用LLM生成行程
            itinerary = await self._llm_client.plan_itinerary(
                days=days,
                city=city,
                preferences=pref_list
            )

            logger.info(f"[DEBUG] Generated itinerary for {days} days from {city}")
            return itinerary

        except Exception as e:
            logger.error(f"[DEBUG] LLM itinerary planning failed: {str(e)}")
            # LLM调用失败，fallback到mock服务
            return await self._fallback.plan_itinerary(days, city, preferences, budget)

    async def chat(
        self,
        message: str,
        session_id: Optional[str] = None,
        context: Optional[dict] = None,
        use_rag: bool = True,
        use_agent: bool = True
    ) -> dict:
        """
        智能对话（使用真实LLM API，支持会话历史和Agent工具调用）

        Args:
            message: 用户消息
            session_id: 会话ID
            context: 上下文信息
            use_rag: 是否使用RAG检索增强（默认True）
            use_agent: 是否使用Agent工具调用（默认True）
        """
        # ========== 阶段二：优先尝试Agent工具调用 ==========
        if use_agent and self._agent_executor:
            try:
                result = await self._agent_executor.execute_with_llm(
                    user_query=message,
                    context=context
                )

                # Agent成功执行并使用了工具
                if result.get("success") and result.get("tools_used"):
                    logger.info(f"[Agent] 使用工具: {result['tools_used']}")

                    # 保存对话到会话历史
                    if session_id:
                        from app.services.session_manager import get_session_manager
                        session_mgr = get_session_manager()
                        await session_mgr.add_message(session_id, "user", message)
                        await session_mgr.add_message(
                            session_id,
                            "assistant",
                            result.get("answer", "")
                        )

                    # 添加建议问题
                    suggestions = self._llm_client._generate_suggestions(
                        message,
                        result.get("answer", "")
                    ) if self._llm_client else []

                    return {
                        "reply": result.get("answer", ""),
                        "suggestions": suggestions,
                        "agent_used": True,
                        "tools_used": result.get("tools_used", []),
                        "plan_reasoning": result.get("plan_reasoning", "")
                    }

            except Exception as e:
                logger.error(f"[Agent] 执行失败: {e}，回退到标准对话")

        # 如果LLM客户端未初始化，使用fallback
        if self._llm_client is None:
            logger.warning(f"LLM client not initialized, using fallback")
            return await self._fallback.chat(message, session_id, context)

        try:
            # 获取会话历史
            history = None
            if session_id:
                from app.services.session_manager import get_session_manager
                session_mgr = get_session_manager()
                history = await session_mgr.get_history(session_id)
                logger.info(f"[DEBUG] Session ID: {session_id}")
                logger.info(f"[DEBUG] History length: {len(history) if history else 0}")

            # 使用RAG检索增强生成
            if use_rag:
                try:
                    from app.services.rag_service import get_rag_service

                    rag_service = get_rag_service()
                    rag_response = await rag_service.query(
                        question=message,
                        n_results=3,
                        temperature=0.7
                    )

                    # RAG成功，返回增强后的回答
                    if not rag_response.get("fallback"):
                        logger.info(f"[RAG] Enhanced answer with {rag_response.get('context_used', 0)} context documents")

                        # 保存对话到会话历史
                        if session_id:
                            from app.services.session_manager import get_session_manager
                            session_mgr = get_session_manager()
                            await session_mgr.add_message(session_id, "user", message)
                            await session_mgr.add_message(session_id, "assistant", rag_response.get("answer", ""))

                        # 添加建议问题
                        suggestions = self._llm_client._generate_suggestions(message, rag_response.get("answer", ""))

                        return {
                            "reply": rag_response.get("answer", ""),
                            "suggestions": suggestions,
                            "sources": rag_response.get("sources", []),
                            "rag_enhanced": True,
                            "usage": rag_response.get("usage", {})
                        }

                except ImportError:
                    logger.warning("[RAG] RAG service not available, using standard LLM")
                except Exception as e:
                    logger.error(f"[RAG] RAG query failed: {str(e)}, falling back to standard LLM")

            # 标准LLM调用（RAG不可用时）
            response = await self._llm_client.chat_with_suggestions(
                message=message,
                history=history
            )
            logger.info(f"[DEBUG] LLM response: {response.get('reply', '')[:100]}")

            # 保存对话到会话历史
            if session_id:
                from app.services.session_manager import get_session_manager
                session_mgr = get_session_manager()
                await session_mgr.add_message(session_id, "user", message)
                await session_mgr.add_message(session_id, "assistant", response.get("reply", ""))
                logger.info(f"[DEBUG] Saved message to session {session_id}")
                history_check = await session_mgr.get_history(session_id)
                logger.info(f"[DEBUG] Session now has {len(history_check)} messages")

            return response

        except Exception as e:
            # LLM调用失败，fallback到mock服务
            logger.error(f"[DEBUG] LLM call failed: {str(e)}")
            return await self._fallback.chat(message, session_id, context)

    async def get_realtime_info(self) -> dict:
        """
        获取实时信息（包含真实天气数据）
        """
        try:
            # 初始化和风天气客户端
            from app.integrations.qweather_client import QWeatherClient, SHANXI_CITIES

            weather_client = QWeatherClient()

            # 获取山西各城市的天气数据
            cities_weather = await weather_client.get_cities_weather(SHANXI_CITIES)

            # 获取实时客流信息（基于时间感知的模拟数据）
            crowd_info = {}
            for city in SHANXI_CITIES.keys():
                visitor_data = self.dynamic_gen.get_attraction_visitors(2000, 6000)
                crowd_info[city.lower()] = f"{visitor_data['current']}人(当前)"

            # 生成预警信息
            alerts, structured_alerts = await self._generate_weather_alerts(cities_weather)

            # 获取当前时间字符串
            from datetime import datetime
            update_time = datetime.now().strftime("%H:%M")

            # 计算今日游客总数（从所有城市汇总）
            total_visitor_count = sum(
                int(info.split('人')[0]) for info in crowd_info.values()
            )

            return {
                "weather": {
                    "condition": cities_weather.get("太原", {}).get("condition", "晴"),
                    "temperature": cities_weather.get("太原", {}).get("temperature", "18°C"),
                    "humidity": cities_weather.get("太原", {}).get("humidity", "45%"),
                    "wind": cities_weather.get("太原", {}).get("wind_scale", "3级"),
                    "tips": cities_weather.get("太原", {}).get("tips", "适宜游览"),
                    "cities": cities_weather  # 包含所有城市的天气数据
                },
                "crowd_level": crowd_info,
                "alerts": alerts,
                "structured_alerts": structured_alerts,  # 新增：结构化预警数据
                "update_time": f"今天 {update_time}",
                # 修复：添加时间感知字段
                "visitor_today": total_visitor_count,  # 今日游客总数
                "peak_hours": ["10:00-12:00", "14:00-16:00"]  # 高峰时段
            }

        except Exception as e:
            logger.error(f"[DEBUG] Failed to fetch realtime info: {str(e)}")
            # Fallback到mock数据
            return await self._fallback.get_realtime_info()

    async def _generate_weather_alerts(self, cities_weather: dict) -> tuple:
        """
        根据天气情况生成预警信息

        Returns:
            (alerts, structured_alerts) - 字符串格式和结构化格式
        """
        # 使用天气预警服务生成结构化预警
        if self._weather_alert_service:
            try:
                structured_alerts = await self._weather_alert_service.generate_alerts(cities_weather)
                # 转换为字典格式以便JSON序列化
                structured_alerts_dict = [
                    {
                        "id": alert.id,
                        "severity": alert.severity.value,
                        "category": alert.category.value,
                        "title": alert.title,
                        "message": alert.message,
                        "affected_cities": alert.affected_cities,
                        "tourism_impact": alert.tourism_impact,
                        "actionable_advice": alert.actionable_advice,
                        "valid_from": alert.valid_from.isoformat(),
                        "valid_until": alert.valid_until.isoformat() if alert.valid_until else None,
                        "source": alert.source,
                        "metadata": alert.metadata
                    }
                    for alert in structured_alerts
                ]

                # 同时生成字符串格式以保持向后兼容
                alerts = [
                    f"{alert['title']}：{alert['message']}"
                    for alert in structured_alerts_dict[:5]
                ]

                return alerts, structured_alerts_dict
            except Exception as e:
                logger.warning(f"Failed to generate structured alerts: {e}")

        # Fallback到简单的预警生成
        alerts = []
        for city, weather in cities_weather.items():
            condition = weather.get("condition", "")
            temperature = weather.get("temperature", "20°C")

            # 温度预警
            temp_val = int(temperature.replace("°C", ""))
            if temp_val > 35:
                alerts.append(f"{city}高温预警：气温{temperature}，注意防暑降温")
            elif temp_val < -5:
                alerts.append(f"{city}低温预警：气温{temperature}，注意保暖")

            # 天气预警
            if "雨" in condition and "大" in condition:
                alerts.append(f"{city}暴雨预警：请避免户外活动")
            elif "雪" in condition:
                alerts.append(f"{city}降雪预警：路面湿滑，注意安全")

        return alerts[:5], []  # 最多返回5条预警，无结构化数据

    # ========== 酒店预订接口 ==========

    async def get_hotels(
        self,
        city: Optional[str] = None,
        check_in: Optional[date] = None,
        check_out: Optional[date] = None,
        guests: int = 2,
        price_min: Optional[int] = None,
        price_max: Optional[int] = None,
        hotel_type: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        搜索酒店

        Args:
            city: 城市名称
            check_in: 入住日期
            check_out: 退房日期
            guests: 客人数
            price_min: 最低价格
            price_max: 最高价格
            hotel_type: 酒店类型
            limit: 返回数量限制

        Returns:
            酒店列表
        """
        if self._booking_client:
            return await self._booking_client.search_hotels(
                city=city,
                check_in=check_in,
                check_out=check_out,
                guests=guests,
                price_min=price_min,
                price_max=price_max,
                hotel_type=hotel_type,
                limit=limit
            )
        return await self._fallback.get_hotels(
            city, check_in, check_out, guests,
            price_min, price_max, hotel_type, limit
        )

    async def get_hotel_detail(self, hotel_id: str) -> Optional[Dict[str, Any]]:
        """
        获取酒店详情

        Args:
            hotel_id: 酒店ID

        Returns:
            酒店详情
        """
        if self._booking_client:
            return await self._booking_client.get_hotel_detail(hotel_id)
        return await self._fallback.get_hotel_detail(hotel_id)

    async def check_hotel_availability(
        self,
        hotel_id: str,
        check_in: date,
        check_out: date,
        guests: int = 2
    ) -> Dict[str, Any]:
        """
        检查酒店可用性

        Args:
            hotel_id: 酒店ID
            check_in: 入住日期
            check_out: 退房日期
            guests: 客人数

        Returns:
            可用性信息
        """
        if self._booking_client:
            return await self._booking_client.check_availability(
                hotel_id, check_in, check_out, guests
            )
        return await self._fallback.check_hotel_availability(
            hotel_id, check_in, check_out, guests
        )

    async def book_hotel(
        self,
        hotel_id: str,
        check_in: date,
        check_out: date,
        guest_name: str,
        guest_phone: str,
        room_type: str,
        guests: int = 2,
        special_requests: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        预订酒店

        Args:
            hotel_id: 酒店ID
            check_in: 入住日期
            check_out: 退房日期
            guest_name: 客人姓名
            guest_phone: 客人电话
            room_type: 房型
            guests: 客人数
            special_requests: 特殊要求

        Returns:
            预订结果
        """
        if self._booking_client:
            return await self._booking_client.create_booking(
                hotel_id, check_in, check_out,
                guest_name, guest_phone, room_type,
                guests, special_requests
            )
        return await self._fallback.book_hotel(
            hotel_id, check_in, check_out,
            guest_name, guest_phone, room_type,
            guests, special_requests
        )

    # ========== 企业端接口 ==========

    async def get_dashboard_stats(
        self,
        time_range: str = "7d"
    ) -> dict:
        """
        获取仪表板统计数据

        TODO: 从真实数据源获取
        """
        return await self._fallback.get_dashboard_stats(time_range)

    async def get_customer_analytics(
        self,
        dimension: str = "all"
    ) -> dict:
        """
        获取客户分析数据

        TODO: 从真实数据源分析
        - 运营商信令数据分析用户归属地
        - 分析用户年龄段分布
        - 分析旅游偏好
        """
        return await self._fallback.get_customer_analytics(dimension)

    async def get_marketing_analysis(self) -> dict:
        """
        获取营销分析

        TODO: 实现真实的营销分析算法
        - 基于历史数据预测市场机会
        - 分析渠道转化率
        """
        return await self._fallback.get_marketing_analysis()

    async def get_operations_report(
        self,
        days: int = 7,
        format_type: str = "summary"
    ) -> dict:
        """
        获取运营报告

        TODO: 生成真实的运营报告
        - 汇总收入数据
        - 分析运营趋势
        - 生成改进建议
        """
        return await self._fallback.get_operations_report(days, format_type)

    async def get_enterprise_alerts(self) -> list:
        """
        获取企业预警信息

        TODO: 从真实监控系统获取预警
        - 客流超载预警
        - 服务质量预警
        - 设施故障预警
        """
        return await self._fallback.get_enterprise_alerts()

    # ========== 政府端接口 ==========

    async def get_government_dashboard(
        self,
        region: str = "all"
    ) -> dict:
        """
        获取政府决策指挥舱数据

        TODO: 从真实数据源获取
        - 全省游客统计
        - 各地市数据汇总
        - 安全事件统计
        """
        return await self._fallback.get_government_dashboard(region)

    async def get_heatmap_data(
        self,
        level: str = "city",
        date: str = "today"
    ) -> dict:
        """
        获取热力图数据

        TODO: 从真实信令数据生成
        """
        return await self._fallback.get_heatmap_data(level, date)

    async def get_forecasts(
        self,
        days: int = 7,
        region: str = "all"
    ) -> dict:
        """
        获取客流预测

        TODO: 接入真实预测模型
        """
        return await self._fallback.get_forecasts(days, region)

    async def get_regional_analysis(self) -> dict:
        """
        获取区域分析

        TODO: 从真实数据源分析
        - 客流流向分析
        - 区域排名统计
        - 经济影响评估
        """
        return await self._fallback.get_regional_analysis()

    async def get_government_alerts(self) -> list:
        """
        获取政府预警信息

        TODO: 从真实监控系统获取
        - 客流超载预警
        - 天气预警（接入气象局API）
        - 安全事件预警
        """
        return await self._fallback.get_government_alerts()

    async def get_decision_report(
        self,
        report_type: str = "daily",
        date: Optional[str] = None
    ) -> dict:
        """
        获取决策报告

        TODO: 生成真实的决策报告
        - 汇总各类统计数据
        - 分析当前形势
        - 提出决策建议
        """
        return await self._fallback.get_decision_report(report_type, date)
