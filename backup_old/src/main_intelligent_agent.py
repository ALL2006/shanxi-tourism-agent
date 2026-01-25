"""
山西智慧文旅AI智能体主入口
集成对话引擎、数据服务和可视化组件
"""

import streamlit as st
import sys
import os
import json
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any

# 添加项目路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.dialogue_engine import DialogueEngine, DialogueContext, UserRole, IntentType
from src.data.data_service import DataService
from src.visualizations.dashboard_components import DashboardVisualizer

class IntelligentAgent:
    """智能体主类"""

    def __init__(self):
        # 初始化核心组件
        self.dialogue_engine = DialogueEngine()
        self.data_service = DataService()
        self.visualizer = DashboardVisualizer()

        # 初始化会话状态
        self._init_session_state()

    def _init_session_state(self):
        """初始化会话状态"""
        if 'user_role' not in st.session_state:
            st.session_state.user_role = '游客'
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'dialogue_context' not in st.session_state:
            st.session_state.dialogue_context = DialogueContext(
                user_id="anonymous",
                role=UserRole.TOURIST,
                history=[],
                entities={},
                intent=IntentType.OTHER,
                state={},
                timestamp=datetime.now()
            )

    def render_role_selector(self):
        """渲染角色选择器"""
        st.sidebar.markdown("### 🎯 选择您的角色")

        role_map = {
            "🏛️ 政府管理者": UserRole.GOVERNMENT,
            "🏨 企业经营者": UserRole.ENTERPRISE,
            "🧳 游客": UserRole.TOURIST
        }

        selected = st.sidebar.selectbox(
            "我是...",
            list(role_map.keys()),
            index=2,
            format_func=lambda x: x.split(' ')[1] if ' ' in x else x
        )

        # 更新角色
        new_role = role_map[selected]
        if st.session_state.user_role != new_role.value:
            st.session_state.user_role = new_role.value
            st.session_state.dialogue_context.role = new_role
            st.session_state.chat_history = []  # 清空聊天历史

        # 显示当前角色
        st.sidebar.markdown(f"""
        <div style="background: linear-gradient(45deg, #4CAF50, #45a049);
                    color: white; padding: 0.5rem 1rem;
                    border-radius: 25px; text-align: center;">
            当前角色：{st.session_state.user_role}
        </div>
        """, unsafe_allow_html=True)

    def render_government_dashboard(self):
        """渲染政府仪表板"""
        st.header("🏛️ 政府管理决策中心")

        # 创建标签页
        tabs = st.tabs(["📊 实时监控", "📈 预测分析", "⚠️ 预警系统", "🤖 智能助手"])

        with tabs[0]:
            self._render_real_time_monitoring()

        with tabs[1]:
            self._render_prediction_analysis()

        with tabs[2]:
            self._render_alert_system()

        with tabs[3]:
            self._render_intelligent_assistant()

    def _render_real_time_monitoring(self):
        """实时监控"""
        # KPI卡片
        col1, col2, col3, col4 = st.columns(4)

        area_stats = self.data_service.get_area_statistics()
        insights = self.data_service.tourism_insights

        with col1:
            if insights:
                st.metric("总游客数", f"{insights.get('overview', {}).get('total_users', 0):,}")
        with col2:
            if insights:
                st.metric("活跃用户", f"{insights.get('overview', {}).get('total_user_days', 0):,}")
        with col3:
            st.metric("监测区域", area_stats.get('total_areas', 2042))
        with col4:
            st.metric("数据更新", "实时")

        # 客流分布图
        st.subheader("客流分布热力图")

        if hasattr(self.data_service.enhanced_data, '__len__') and len(self.data_service.enhanced_data) > 0:
            heatmap_fig = self.visualizer.create_crowd_heatmap(self.data_service.enhanced_data)
            st.plotly_chart(heatmap_fig, use_container_width=True)

        # 城市分布
        city_dist = self.data_service.get_city_distribution()
        if city_dist['distribution']:
            geo_fig = self.visualizer.create_geographic_distribution(self.data_service.enhanced_data)
            st.plotly_chart(geo_fig, use_container_width=True)

    def _render_prediction_analysis(self):
        """预测分析"""
        st.subheader("客流趋势预测")

        # 选择预测区域
        hot_areas = list(self.data_service.get_area_statistics().get('hot_areas', {}).keys())[:5]
        if not hot_areas:
            hot_areas = ['5470', '5450', '5490']

        selected_area = st.selectbox("选择预测区域", hot_areas)

        if st.button("生成预测", key="predict"):
            with st.spinner("正在生成预测..."):
                predictions = self.data_service.predict_crowd(selected_area, 7)

                # 展示预测结果
                dates = [p['date'] for p in predictions]
                values = [p['predicted_visitors'] for p in predictions]

                fig = self.visualizer.create_trend_chart(
                    pd.DataFrame({'date': dates, 'visitors': values}),
                    f"区域 {selected_area} 未来7天客流预测"
                )
                st.plotly_chart(fig, use_container_width=True)

                # 决策建议
                st.subheader("智能决策建议")
                avg_visitors = np.mean(values)
                if avg_visitors > 3000:
                    st.warning("⚠️ 预测客流量较高，建议启动分流预案")
                elif avg_visitors > 2000:
                    st.info("ℹ️ 客流量适中，建议加强服务保障")
                else:
                    st.success("✅ 客流量较低，可加大宣传推广")

    def _render_alert_system(self):
        """预警系统"""
        st.subheader("实时预警信息")

        # 模拟预警数据
        alerts = [
            {
                "level": "高",
                "area": "平遥古城",
                "message": "当前客流量达到最大承载量的90%",
                "time": "10分钟前",
                "action": "建议立即启动应急预案"
            },
            {
                "level": "中",
                "area": "五台山",
                "message": "停车场使用率超过80%",
                "time": "25分钟前",
                "action": "建议引导至备用停车场"
            },
            {
                "level": "低",
                "area": "乔家大院",
                "message": "游客排队时间超过30分钟",
                "time": "1小时前",
                "action": "建议增开服务窗口"
            }
        ]

        for alert in alerts:
            color = {
                "高": "#FF4444",
                "中": "#FFA726",
                "低": "#66BB6A"
            }

            st.markdown(f"""
            <div style="background: {color[alert['level']]}20;
                        border-left: 4px solid {color[alert['level']]};
                        padding: 1rem; margin-bottom: 1rem; border-radius: 5px;">
                <strong>{alert['level']}级预警</strong> - {alert['area']}<br>
                {alert['message']}<br>
                <strong>建议：</strong>{alert['action']}<br>
                <small>{alert['time']}</small>
            </div>
            """, unsafe_allow_html=True)

    def _render_intelligent_assistant(self):
        """智能助手"""
        st.subheader("🤖 政务智能助手")

        # 预设问题
        preset_questions = [
            "五一假期客流预测如何？",
            "如何优化景区资源分配？",
            "分析近期游客来源变化",
            "生成本月旅游数据报告"
        ]

        selected_question = st.selectbox("选择或输入问题：", preset_questions)

        if st.button("发送", key="gov_query"):
            # 使用对话引擎处理
            context = st.session_state.dialogue_context
            response = self.dialogue_engine.process_dialogue(selected_question, context)
            st.success(response)

            # 生成相关图表
            if "预测" in selected_question:
                # 生成预测图表
                dates = pd.date_range(start=datetime.now(), periods=7)
                values = np.random.randint(1000, 3000, size=7)
                fig = self.visualizer.create_trend_chart(
                    pd.DataFrame({'date': dates, 'visitors': values}),
                    "客流预测趋势"
                )
                st.plotly_chart(fig, use_container_width=True)

    def render_enterprise_dashboard(self):
        """渲染企业仪表板"""
        st.header("🏨 企业经营分析平台")

        tabs = st.tabs(["👥 客户分析", "💰 营销策略", "📊 运营优化", "🤖 智能顾问"])

        with tabs[0]:
            self._render_customer_analysis()

        with tabs[1]:
            self._render_marketing_strategy()

        with tabs[2]:
            self._render_operation_optimization()

        with tabs[3]:
            self._render_business_consultant()

    def _render_customer_analysis(self):
        """客户分析"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("客户来源地分布")
            city_dist = self.data_service.get_city_distribution()
            if city_dist['distribution']:
                fig = self.visualizer.create_pie_chart(
                    dict(list(city_dist['distribution'].items())[:6]),
                    "游客来源地分布"
                )
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("客户消费偏好")
            # 模拟消费数据
            spending_data = {
                "住宿": 4500,
                "餐饮": 3200,
                "门票": 2800,
                "购物": 2100,
                "交通": 1800
            }
            fig = self.visualizer.create_bar_chart(spending_data, "各类消费分布")
            st.plotly_chart(fig, use_container_width=True)

        # 人口统计
        st.subheader("客户画像分析")
        demographics = self.data_service.get_visitor_demographics()

        if demographics['user_type']:
            fig = self.visualizer.create_pie_chart(demographics['user_type'], "客户类型分布")
            st.plotly_chart(fig, use_container_width=True)

    def _render_marketing_strategy(self):
        """营销策略"""
        business_insights = self.data_service.get_business_insights()

        st.subheader("市场洞察")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("年游客量", f"{business_insights['market_size']['total_tourists']:,}")
        with col2:
            st.metric("增长率", f"{business_insights['market_size']['growth_rate']:.1f}%")
        with col3:
            st.metric("人均消费", f"¥{business_insights['market_size']['avg_spending']}")

        # 客户细分
        st.subheader("客户细分")
        fig = self.visualizer.create_pie_chart(
            business_insights['customer_segments'],
            "客户群体分布"
        )
        st.plotly_chart(fig, use_container_width=True)

        # 营销机会
        st.subheader("营销机会分析")
        for opportunity in business_insights['opportunities']:
            st.info(f"💡 {opportunity}")

    def _render_operation_optimization(self):
        """运营优化"""
        st.subheader("运营效率分析")

        # 设施使用率
        usage_rate = 78  # 模拟数据
        fig = self.visualizer.create_gauge_chart(
            usage_rate,
            "平均设施使用率",
            100
        )
        st.plotly_chart(fig, use_container_width=True)

        # 时间模式
        st.subheader("客流时间模式")
        temporal = self.data_service.get_temporal_patterns()

        if temporal['weekly']:
            fig = self.visualizer.create_bar_chart(temporal['weekly'], "每周客流分布")
            st.plotly_chart(fig, use_container_width=True)

    def _render_business_consultant(self):
        """企业智能顾问"""
        st.subheader("🤖 企业经营智能顾问")

        business_questions = [
            "如何提高酒店入住率？",
            "分析竞品优势和劣势",
            "制定下季度营销计划",
            "优化成本结构建议"
        ]

        selected_question = st.selectbox("选择咨询问题：", business_questions)

        if st.button("获取建议", key="biz_query"):
            context = st.session_state.dialogue_context
            response = self.dialogue_engine.process_dialogue(selected_question, context)
            st.success(response)

    def render_tourist_assistant(self):
        """渲染游客助手"""
        st.header("🧳 智能旅游助手")

        tabs = st.tabs(["🗺️ 行程规划", "🏞️ 景点推荐", "💬 智能问答"])

        with tabs[0]:
            self._render_itinerary_planning()

        with tabs[1]:
            self._render_attraction_recommendation()

        with tabs[2]:
            self._render_smart_qa()

    def _render_itinerary_planning(self):
        """行程规划"""
        st.subheader("定制您的山西之旅")

        col1, col2 = st.columns(2)

        with col1:
            travel_days = st.slider("旅行天数", 1, 7, 3)
            travel_style = st.selectbox(
                "旅行风格",
                ["深度文化游", "休闲度假游", "美食探索游", "摄影采风游", "家庭亲子游"]
            )
            interests = st.multiselect(
                "兴趣偏好",
                ["历史文化", "自然风光", "美食体验", "民俗文化", "宗教文化"],
                default=["历史文化", "美食体验"]
            )

        with col2:
            if st.button("生成行程", type="primary"):
                with st.spinner("正在为您生成专属行程..."):
                    itinerary = self.data_service.get_itinerary_suggestion(travel_days, interests)

                    st.success(f"✨ 为您推荐：{itinerary['name']}")

                    for time_slot, activity in itinerary['itinerary'].items():
                        st.write(f"**{time_slot}**：{activity}")

    def _render_attraction_recommendation(self):
        """景点推荐"""
        st.subheader("必游景点推荐")

        # 获取推荐
        preferences = ["历史文化"]  # 可以从用户选择获取
        recommendations = self.data_service.get_attraction_recommendations(preferences)

        # 显示景点
        cols = st.columns(2)
        for i, attraction in enumerate(recommendations):
            with cols[i % 2]:
                st.markdown(f"""
                <div style="background: white; padding: 1.5rem; border-radius: 10px;
                            box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 1rem;">
                    <h3>{attraction['name']}</h3>
                    <p>⭐ {attraction['rating']}</p>
                    <p>{attraction['description']}</p>
                    <p><strong>标签：</strong>{', '.join(attraction['tags'])}</p>
                    <p><strong>建议游玩：</strong>{attraction['avg_stay_time']}</p>
                </div>
                """, unsafe_allow_html=True)

    def _render_smart_qa(self):
        """智能问答"""
        st.subheader("💬 旅游智能问答")

        # 显示聊天历史
        if st.session_state.chat_history:
            for chat in st.session_state.chat_history:
                if chat['role'] == 'user':
                    st.markdown(f"""
                    <div style="background: #e3f2fd; padding: 1rem; border-radius: 10px;
                                margin-bottom: 1rem; text-align: right;">
                        <strong>您：</strong>{chat['message']}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="background: white; padding: 1rem; border-radius: 10px;
                                box-shadow: 0 2px 5px rgba(0,0,0,0.1); margin-bottom: 1rem;">
                        <strong>助手：</strong>{chat['message']}
                    </div>
                    """, unsafe_allow_html=True)

        # 输入区域
        col1, col2 = st.columns([4, 1])

        with col1:
            user_input = st.text_input("输入您的问题：", key="tourist_question")

        with col2:
            send_button = st.button("发送", type="primary")

        # 快捷问题
        common_questions = [
            "山西必游景点有哪些？",
            "山西有什么特色美食？",
            "最佳旅游季节是什么时候？",
            "如何规划山西旅游路线？"
        ]

        st.markdown("#### 快捷提问")
        selected_q = st.selectbox("选择常见问题：", [""] + common_questions)

        # 处理用户输入
        if (send_button and user_input) or selected_q:
            question = selected_q if selected_q else user_input

            # 添加到历史
            st.session_state.chat_history.append({
                'role': 'user',
                'message': question,
                'timestamp': datetime.now()
            })

            # 使用对话引擎处理
            context = st.session_state.dialogue_context
            response = self.dialogue_engine.process_dialogue(question, context)

            # 添加回复到历史
            st.session_state.chat_history.append({
                'role': 'bot',
                'message': response,
                'timestamp': datetime.now()
            })

            # 刷新页面
            st.rerun()

    def run(self):
        """运行智能体"""
        # 页面配置
        st.set_page_config(
            page_title="山西智慧文旅智能体",
            page_icon="🏞️",
            layout="wide"
        )

        # 自定义样式
        st.markdown("""
        <style>
            .main-header {
                font-size: 2.5rem;
                color: #1f77b4;
                text-align: center;
                margin-bottom: 2rem;
            }
        </style>
        """, unsafe_allow_html=True)

        # 主标题
        st.markdown('<h1 class="main-header">🏞️ 山西智慧文旅AI智能体</h1>', unsafe_allow_html=True)

        # 侧边栏 - 角色选择
        self.render_role_selector()

        # 根据角色渲染不同界面
        if st.session_state.user_role == '政府':
            self.render_government_dashboard()
        elif st.session_state.user_role == '企业':
            self.render_enterprise_dashboard()
        else:  # 游客
            self.render_tourist_assistant()

        # 页脚
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: #666; padding: 20px;'>
            <p>🏞️ 山西智慧文旅AI智能体 | 基于运营商大数据 | 为您提供智能旅游服务</p>
        </div>
        """, unsafe_allow_html=True)

# 运行应用
if __name__ == "__main__":
    agent = IntelligentAgent()
    agent.run()