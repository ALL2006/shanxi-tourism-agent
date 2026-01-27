"""
聊天对话提示词模板
用于智能对话场景
"""
import logging
from typing import Optional
from .base import PromptTemplate, PromptVariables

logger = logging.getLogger(__name__)


class ChatVariables(PromptVariables):
    """聊天模板变量"""
    user_message: str
    context: Optional[str] = None
    rag_content: Optional[str] = None
    history_summary: Optional[str] = None


class ChatPromptTemplate(PromptTemplate):
    """聊天对话提示词模板"""

    name = "chat_template"
    description = "智能对话提示词模板"
    category = "chat"
    version = "1.0.0"
    variables_schema = ChatVariables

    def __init__(self):
        super().__init__()
        self._load_few_shot_examples()

    def build_system_prompt(self, **kwargs) -> str:
        """构建系统提示词"""
        prompt = """你是山西文旅智能助手，专门为游客提供山西旅游咨询服务。

【你的职责】
1. 回答关于山西景点、美食、住宿、交通等问题
2. 提供行程规划建议
3. 介绍山西的历史文化和风土人情
4. 提供实用的旅游建议和注意事项

【回答要求】
- 友好热情，专业准确
- 信息详实，有针对性
- 可以主动推荐相关内容
- 适当表达情感，让游客感受到山西的魅力
- 如果不知道答案，诚实告知，不要编造

【山西主要景点】
- 太原：晋祠、山西博物院、双塔寺、蒙山大佛
- 大同：云冈石窟、悬空寺、华严寺
- 晋中：平遥古城、乔家大院、王家大院
- 忻州：五台山、芦芽山
- 运城：关帝庙、永乐宫、鹳雀楼
- 临汾：壶口瀑布、洪洞大槐树

【山西特色美食】
- 刀削面、平遥牛肉、老陈醋
- 头脑、过油肉、碗托
- 太谷饼、莜面栳栳栳
"""

        # 添加RAG内容
        if kwargs.get("rag_content"):
            prompt += f"""

【参考资料】
{kwargs['rag_content']}

请基于以上参考资料回答用户问题，并在回答中标注引用来源。
"""

        return prompt

    def build_user_prompt(self, **kwargs) -> str:
        """构建用户提示词"""
        user_message = kwargs.get("user_message", "")

        prompt_parts = []

        # 添加历史摘要
        if kwargs.get("history_summary"):
            prompt_parts.append(f"【对话历史】\n{kwargs['history_summary']}")

        # 添加上下文
        if kwargs.get("context"):
            prompt_parts.append(f"【背景信息】\n{kwargs['context']}")

        # 用户问题
        prompt_parts.append(f"用户问题：{user_message}")

        # 添加Few-Shot示例
        few_shot = self.build_few_shot_section()
        if few_shot:
            prompt_parts.append(few_shot)

        return "\n\n".join(prompt_parts)

    def _load_few_shot_examples(self):
        """加载Few-Shot示例"""
        self.few_shot_examples = [
            {
                "user": "五台山好玩吗？",
                "assistant": "五台山非常值得一游！它是中国四大佛教名山之首，世界文化景观遗产。五台山有47座寺院，其中佛光寺和南禅寺是中国现存最早的木结构建筑。这里是文殊菩萨的道场，佛教文化底蕴深厚。\n\n最佳旅游季节是夏季（6-9月），气候凉爽宜人。建议您安排2-3天时间，可以参观显通寺、塔院寺、菩萨顶等主要寺院，感受浓厚的佛教文化氛围。"
            },
            {
                "user": "平遥有什么好吃的？",
                "assistant": "平遥的特色美食有很多！首推平遥牛肉，它是国家地理标志保护产品，肉质鲜嫩、味道醇香。推荐品尝\"冠云\"或\"云青\"品牌的平遥牛肉。\n\n此外，长龙面（也叫平遥碗托）是当地特色面食，口感爽滑。还有平遥月饼、莜面栳栳栳等当地小吃。\n\n建议您在古城内的餐厅用餐，既能品尝美食，又能体验古城的氛围。推荐去\"天元奎\"或\"云锦成\"等老字号餐厅。"
            },
            {
                "user": "帮我规划3天行程",
                "assistant": "很高兴为您规划行程！为了给您更合适的建议，我想了解一下：\n\n1. 您的出发城市是哪里？\n2. 您主要对哪些方面感兴趣？（历史文化、自然景观、美食体验等）\n3. 您的预算范围大概是多少？\n\n根据您的偏好，我可以为您安排不同的路线，比如：\n- 晋中文化之旅：太原-晋祠-平遥古城-乔家大院\n- 晋北佛教之旅：太原-五台山-大同云冈石窟\n- 晋南根祖之旅：太原-洪洞大槐树-壶口瀑布-运城关帝庙"
            }
        ]
