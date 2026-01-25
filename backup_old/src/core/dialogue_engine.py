"""
智能对话引擎核心模块
实现感知-决策-执行循环，支持多轮对话和上下文管理
"""

import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
from enum import Enum

# 意图类型枚举
class IntentType(Enum):
    QUERY = "查询"  # 信息查询
    RECOMMEND = "推荐"  # 推荐请求
    PLAN = "规划"  # 行程规划
    ANALYZE = "分析"  # 数据分析
    PREDICT = "预测"  # 预测询问
    ALERT = "预警"  # 预警信息
    OTHER = "其他"  # 其他

# 用户角色枚举
class UserRole(Enum):
    GOVERNMENT = "政府"
    ENTERPRISE = "企业"
    TOURIST = "游客"

@dataclass
class DialogueContext:
    """对话上下文"""
    user_id: str
    role: UserRole
    history: List[Dict]  # 对话历史
    entities: Dict[str, Any]  # 提取的实体
    intent: IntentType  # 当前意图
    state: Dict[str, Any]  # 对话状态
    timestamp: datetime  # 最后更新时间

class DialogueEngine:
    """智能对话引擎"""

    def __init__(self, knowledge_base_path: str = None):
        self.knowledge_base = {}
        self.intent_patterns = self._init_intent_patterns()
        self.entity_extractors = self._init_entity_extractors()
        self.response_templates = self._init_response_templates()

        if knowledge_base_path:
            self.load_knowledge_base(knowledge_base_path)

    def _init_intent_patterns(self) -> Dict[IntentType, List[str]]:
        """初始化意图识别模式"""
        return {
            IntentType.QUERY: [
                r"查询|查看|了解|告诉我|.*怎么样",
                r"多少|什么|如何|怎么",
                r"客流|游客|人数|数据"
            ],
            IntentType.RECOMMEND: [
                r"推荐|建议|哪里|哪个好",
                r"景点|酒店|餐厅|路线",
                r"适合|喜欢|偏爱"
            ],
            IntentType.PLAN: [
                r"规划|计划|行程|安排",
                r"几天|路线|旅游",
                r"制定|设计"
            ],
            IntentType.ANALYZE: [
                r"分析|报告|洞察|趋势",
                r"来源|分布|占比",
                r"增长|下降|变化"
            ],
            IntentType.PREDICT: [
                r"预测|预计|未来|将会",
                r"多少|趋势|增长",
                r"客流|游客"
            ],
            IntentType.ALERT: [
                r"预警|警报|异常|风险",
                r"拥挤|超载|危险"
            ]
        }

    def _init_entity_extractors(self) -> Dict[str, re.Pattern]:
        """初始化实体提取器"""
        return {
            'location': re.compile(r'(平遥|五台山|乔家大院|云冈石窟|太原|大同|晋城|运城|临汾|长治|晋中)'),
            'time': re.compile(r'(\d+天|\d+天|\d+小时|明天|后天|下周|本月|五一|国庆|周末)'),
            'number': re.compile(r'(\d+|[一二三四五六七八九十]+)'),
            'budget': re.compile(r'(元|万|千|经济|舒适|豪华)'),
            'preference': re.compile(r'(文化|历史|自然|美食|民俗|宗教|红色|现代|亲子|摄影|休闲|深度)')
        }

    def _init_response_templates(self) -> Dict[str, Dict]:
        """初始化响应模板"""
        return {
            'government': {
                'query': "根据最新数据分析，{answer}。建议关注{focus}。",
                'predict': "基于预测模型分析，{area}预计{time}的客流量为{number}人次，{suggestion}。",
                'analyze': "数据分析显示：{finding}。{implication}。",
                'alert': "⚠️ 预警信息：{alert}。{action}。"
            },
            'enterprise': {
                'query': "根据市场分析，{answer}。{opportunity}。",
                'recommend': "针对您的需求，推荐{recommendation}。预计效果：{effect}。",
                'analyze': "客户分析表明：{insight}。{strategy}。",
                'plan': "营销计划建议：{plan}。预算：{budget}。"
            },
            'tourist': {
                'query': "{answer}。💡 小贴士：{tip}。",
                'recommend': "根据您的偏好，推荐{recommendation}。{description}",
                'plan': "为您定制{days}天行程：{itinerary}。{note}",
                'other': "感谢您的提问！{help}。"
            }
        }

    def load_knowledge_base(self, file_path: str):
        """加载知识库"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
        except Exception as e:
            print(f"加载知识库失败: {e}")
            self.knowledge_base = {}

    def perceive(self, user_input: str, context: DialogueContext) -> Tuple[IntentType, Dict[str, Any]]:
        """感知阶段：意图识别和实体提取"""
        # 意图识别
        intent = self._classify_intent(user_input)

        # 实体提取
        entities = self._extract_entities(user_input)

        # 更新上下文中的实体
        context.entities.update(entities)
        context.intent = intent

        return intent, entities

    def decide(self, intent: IntentType, entities: Dict[str, Any], context: DialogueContext) -> Dict[str, Any]:
        """决策阶段：生成决策信息"""
        decision = {
            'intent': intent,
            'entities': entities,
            'role': context.role.value,
            'action': None,
            'parameters': {},
            'data_needed': []
        }

        # 根据意图和角色生成决策
        if context.role == UserRole.GOVERNMENT:
            decision = self._government_decision(intent, entities, decision)
        elif context.role == UserRole.ENTERPRISE:
            decision = self._enterprise_decision(intent, entities, decision)
        elif context.role == UserRole.TOURIST:
            decision = self._tourist_decision(intent, entities, decision)

        return decision

    def execute(self, decision: Dict[str, Any], context: DialogueContext) -> str:
        """执行阶段：生成响应"""
        role = context.role.value
        intent = decision['intent']

        # 获取响应模板
        template = self.response_templates.get(role, {}).get(intent.value,
                 self.response_templates[role]['other'])

        # 填充模板参数
        response = self._fill_template(template, decision, context)

        # 更新对话历史
        context.history.append({
            'timestamp': datetime.now(),
            'user_input': context.entities.get('last_input', ''),
            'bot_response': response,
            'intent': intent.value,
            'entities': decision['entities']
        })

        return response

    def _classify_intent(self, text: str) -> IntentType:
        """分类用户意图"""
        text = text.lower()

        # 遍历所有意图模式
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    return intent

        return IntentType.OTHER

    def _extract_entities(self, text: str) -> Dict[str, Any]:
        """提取实体信息"""
        entities = {}

        for entity_type, pattern in self.entity_extractors.items():
            matches = pattern.findall(text)
            if matches:
                entities[entity_type] = matches

        entities['last_input'] = text
        return entities

    def _government_decision(self, intent: IntentType, entities: Dict[str, Any], decision: Dict) -> Dict:
        """政府用户决策逻辑"""
        if intent == IntentType.QUERY:
            decision['action'] = 'query_data'
            if 'location' in entities:
                decision['parameters']['area'] = entities['location'][0]
                decision['data_needed'] = ['area_stats', 'crowd_level']

        elif intent == IntentType.PREDICT:
            decision['action'] = 'predict_crowd'
            if 'location' in entities:
                decision['parameters']['area'] = entities['location'][0]
            if 'time' in entities:
                decision['parameters']['time_range'] = entities['time'][0]
            decision['data_needed'] = ['historical_data', 'weather', 'events']

        elif intent == IntentType.ALERT:
            decision['action'] = 'check_alerts'
            decision['parameters']['alert_type'] = 'crowd_overload'
            decision['data_needed'] = ['real_time_crowd', 'capacity']

        return decision

    def _enterprise_decision(self, intent: IntentType, entities: Dict[str, Any], decision: Dict) -> Dict:
        """企业用户决策逻辑"""
        if intent == IntentType.QUERY:
            decision['action'] = 'business_analytics'
            decision['data_needed'] = ['customer_demographics', 'spending_patterns']

        elif intent == IntentType.RECOMMEND:
            decision['action'] = 'marketing_recommendation'
            if 'preference' in entities:
                decision['parameters']['target_group'] = entities['preference']
            decision['data_needed'] = ['market_opportunities', 'competitor_analysis']

        elif intent == IntentType.ANALYZE:
            decision['action'] = 'performance_analysis'
            decision['data_needed'] = ['revenue_data', 'customer_feedback', 'occupancy_rates']

        return decision

    def _tourist_decision(self, intent: IntentType, entities: Dict[str, Any], decision: Dict) -> Dict:
        """游客用户决策逻辑"""
        if intent == IntentType.QUERY:
            decision['action'] = 'tourist_info'
            if 'location' in entities:
                decision['parameters']['destination'] = entities['location'][0]
            decision['data_needed'] = ['attractions', 'facilities']

        elif intent == IntentType.RECOMMEND:
            decision['action'] = 'recommend_attractions'
            if 'preference' in entities:
                decision['parameters']['interests'] = entities['preference']
            if 'budget' in entities:
                decision['parameters']['budget'] = entities['budget'][0]
            decision['data_needed'] = ['attractions', 'reviews', 'pricing']

        elif intent == IntentType.PLAN:
            decision['action'] = 'create_itinerary'
            if 'time' in entities:
                decision['parameters']['duration'] = entities['time'][0]
            if 'location' in entities:
                decision['parameters']['destinations'] = entities['location']
            decision['data_needed'] = ['routes', 'timings', 'recommendations']

        return decision

    def _fill_template(self, template: str, decision: Dict, context: DialogueContext) -> str:
        """填充响应模板"""
        # 这里应该调用实际的数据分析服务
        # 现在使用模拟数据
        entities = decision['entities']

        # 模拟数据获取
        mock_data = self._get_mock_data(decision, context)

        # 替换模板变量
        try:
            response = template.format(**mock_data)
        except KeyError as e:
            response = "抱歉，我暂时无法处理这个请求。请尝试重新表述您的问题。"

        return response

    def _get_mock_data(self, decision: Dict, context: DialogueContext) -> Dict:
        """获取模拟数据（实际应用中应调用真实服务）"""
        mock_data = {
            'answer': "当前数据正在更新中",
            'focus': "客流变化趋势",
            'area': entities.get('location', ['平遥古城'])[0] if 'location' in entities else "该区域",
            'time': "未来3天",
            'number': "约5,000",
            'suggestion': "建议提前做好分流准备",
            'finding': "游客来源主要集中在京津冀地区",
            'implication': "建议加大在这些地区的营销投入",
            'alert': "平遥古城客流量接近最大承载量",
            'action': "建议立即启动应急预案",
            'opportunity': "建议推出针对性营销活动",
            'recommendation': "平遥古城-乔家大院经典路线",
            'effect': "预计可提升客户满意度20%",
            'insight': "文化探索者类型客户占比最高",
            'strategy': "建议加强文化体验项目开发",
            'plan': "社交媒体推广 + OTA平台合作",
            'budget': "预算10-20万元",
            'tip': "建议提前预订门票以避免排队",
            'description': "这是山西最具代表性的文化路线",
            'days': entities.get('time', ['3'])[0] if 'time' in entities else "3",
            'itinerary': "Day1: 太原→平遥古城\nDay2: 乔家大院→五台山\nDay3: 返回",
            'note': "建议提前查看天气情况",
            'help': "我可以帮您推荐景点、规划路线、介绍美食等"
        }

        return mock_data

    def process_dialogue(self, user_input: str, context: DialogueContext) -> str:
        """处理对话（完整的感知-决策-执行流程）"""
        # 感知阶段
        intent, entities = self.perceive(user_input, context)

        # 决策阶段
        decision = self.decide(intent, entities, context)

        # 执行阶段
        response = self.execute(decision, context)

        return response

# 示例使用
if __name__ == "__main__":
    # 创建对话引擎
    engine = DialogueEngine()

    # 创建对话上下文
    context = DialogueContext(
        user_id="user123",
        role=UserRole.TOURIST,
        history=[],
        entities={},
        intent=IntentType.OTHER,
        state={},
        timestamp=datetime.now()
    )

    # 模拟对话
    test_inputs = [
        "我想了解平遥古城",
        "帮我规划3天山西旅游路线",
        "有什么特色美食推荐吗？"
    ]

    for input_text in test_inputs:
        print(f"\n用户: {input_text}")
        response = engine.process_dialogue(input_text, context)
        print(f"助手: {response}")