"""
山西旅游知识图谱服务
提供实体和关系管理、图查询、可视化导出等功能
"""
import logging
import json
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)

# 尝试导入NetworkX
try:
    import networkx as nx
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False
    logger.warning("NetworkX未安装，知识图谱功能将受限")


class KnowledgeGraphService:
    """
    山西旅游知识图谱服务

    功能：
    - 实体管理：添加、查询、更新、删除实体
    - 关系管理：添加、查询、删除关系
    - 图查询：路径查找、邻居查询、子图提取
    - 数据导出：JSON格式、D3.js格式
    """

    # 实体类型定义
    ENTITY_TYPES = {
        "City": {
            "description": "城市",
            "attributes": ["name", "region", "population", "description"],
            "example": "太原"
        },
        "Attraction": {
            "description": "景点",
            "attributes": ["name", "city", "type", "rating", "price", "description"],
            "example": "晋祠"
        },
        "Food": {
            "description": "美食",
            "attributes": ["name", "city", "type", "description", "price_range"],
            "example": "刀削面"
        },
        "Hotel": {
            "description": "酒店",
            "attributes": ["name", "city", "star_rating", "price_range", "location"],
            "example": "平遥古城客栈"
        },
        "Route": {
            "description": "路线",
            "attributes": ["name", "duration", "difficulty", "cities", "attractions"],
            "example": "晋北文化之旅"
        },
        "Culture": {
            "description": "文化",
            "attributes": ["name", "period", "description", "related_attractions"],
            "example": "晋商文化"
        },
        "Event": {
            "description": "活动",
            "attributes": ["name", "date", "location", "description"],
            "example": "平遥国际摄影大展"
        }
    }

    # 关系类型定义
    RELATIONSHIP_TYPES = {
        "is_in": "位于",
        "located_in": "位于",
        "famous_for": "以...著名",
        "specialty_food": "特色美食",
        "nearby": "附近",
        "part_of_route": "路线包含",
        "related_culture": "相关文化",
        "has_hotel": "有酒店"
    }

    def __init__(self):
        """初始化知识图谱"""
        if not NETWORKX_AVAILABLE:
            logger.warning("NetworkX不可用，使用内存字典存储")
            self.graph = None
            self._entities: Dict[str, Dict] = {}
            self._relationships: List[Dict] = []
        else:
            self.graph = nx.DiGraph()
            self._entities = {}
            self._relationships = []

        # 初始化数据
        self._initialize_knowledge_base()

        logger.info("[知识图谱] 服务初始化完成")

    def _initialize_knowledge_base(self):
        """初始化山西旅游知识库"""
        # 实体数据
        entities = [
            # 城市
            {"id": "taiyuan", "type": "City", "attributes": {"name": "太原", "region": "中部", "description": "山西省省会，2500多年建城史", "population": 530}},
            {"id": "datong", "type": "City", "attributes": {"name": "大同", "region": "北部", "description": "北魏王朝都城，煤都", "population": 310}},
            {"id": "pingyao", "type": "City", "attributes": {"name": "平遥", "region": "晋中", "description": "世界文化遗产所在地", "population": 50}},
            {"id": "xinzhou", "type": "City", "attributes": {"name": "忻州", "region": "北部", "description": "佛教圣地五台山所在地", "population": 270}},
            {"id": "linfen", "type": "City", "attributes": {"name": "临汾", "region": "南部", "description": "尧都，壶口瀑布所在地", "population": 390}},
            {"id": "yuncheng", "type": "City", "attributes": {"name": "运城", "region": "南部", "description": "关公故里，盐运之城", "population": 470}},
            {"id": "jinzhong", "type": "City", "attributes": {"name": "晋中", "region": "中部", "description": "晋商文化核心区", "population": 330}},
            {"id": "changzhi", "type": "City", "attributes": {"name": "长治", "region": "东南", "description": "太行山水，上党门户", "population": 310}},
            {"id": "jincheng", "type": "City", "attributes": {"name": "晋城", "region": "东南", "description": "煤铁之乡，太行明珠", "population": 220}},
            {"id": "shuozhou", "type": "City", "attributes": {"name": "朔州", "region": "北部", "description": "雁门关外，马邑之乡", "population": 160}},
            {"id": "yangquan", "type": "City", "attributes": {"name": "阳泉", "region": "东部", "description": "中共创建第一城", "population": 120}},
            {"id": "lvliang", "type": "City", "attributes": {"name": "吕梁", "region": "西部", "description": "英雄故乡，红枣之都", "population": 350}},

            # 景点
            {"id": "jinci", "type": "Attraction", "attributes": {"name": "晋祠", "city": "太原", "rating": 5, "type": "5A景区", "price": 80, "description": "中国现存最早的皇家祭祀园林"}},
            {"id": "shanxi_bowuguan", "type": "Attraction", "attributes": {"name": "山西博物院", "city": "太原", "rating": 5, "type": "博物馆", "price": 0, "description": "了解山西历史文化最佳场所"}},
            {"id": "shuangta_si", "type": "Attraction", "attributes": {"name": "双塔寺", "city": "太原", "rating": 4, "type": "景点", "price": 30, "description": "太原标志性建筑"}},
            {"id": "mengshan_fo", "type": "Attraction", "attributes": {"name": "蒙山大佛", "city": "太原", "rating": 4, "type": "景点", "price": 50, "description": "世界上最早的大型石刻佛像之一"}},
            {"id": "yungang_shiku", "type": "Attraction", "attributes": {"name": "云冈石窟", "city": "大同", "rating": 5, "type": "5A景区", "price": 125, "description": "中国四大石窟之一，世界文化遗产"}},
            {"id": "xuanxiao_si", "type": "Attraction", "attributes": {"name": "悬空寺", "city": "大同", "rating": 5, "type": "景点", "price": 125, "description": "中国仅存的佛、道、儒三教合一的独特寺庙"}},
            {"id": "huayan_si", "type": "Attraction", "attributes": {"name": "华严寺", "city": "大同", "rating": 4, "type": "寺庙", "price": 50, "description": "辽金时期佛教建筑艺术典范"}},
            {"id": "jiulong_bi", "type": "Attraction", "attributes": {"name": "九龙壁", "city": "大同", "rating": 4, "type": "景点", "price": 10, "description": "中国三大九龙壁之一，比北京故宫九龙壁早300年"}},
            {"id": "pingyao_gucheng", "type": "Attraction", "attributes": {"name": "平遥古城", "city": "平遥", "rating": 5, "type": "5A景区", "price": 125, "description": "世界文化遗产，完整的明清县城风貌"}},
            {"id": "risheng_chang", "type": "Attraction", "attributes": {"name": "日升昌票号", "city": "平遥", "rating": 5, "type": "景点", "price": 50, "description": "中国第一家票号，汇通天下"}},
            {"id": "qiaojiadayuan", "type": "Attraction", "attributes": {"name": "乔家大院", "city": "晋中", "rating": 5, "type": "5A景区", "price": 115, "description": "北方民居建筑明珠，晋商文化代表"}},
            {"id": "wangjiadayuan", "type": "Attraction", "attributes": {"name": "王家大院", "city": "晋中", "rating": 5, "type": "景点", "price": 55, "description": "中国民居建筑艺术荟萃，民间故宫"}},
            {"id": "wutai_mountain", "type": "Attraction", "attributes": {"name": "五台山", "city": "忻州", "rating": 5, "type": "5A景区", "price": 135, "description": "中国四大佛教名山之首，世界文化景观遗产"}},
            {"id": "foguang_si", "type": "Attraction", "attributes": {"name": "佛光寺", "city": "忻州", "rating": 5, "type": "寺庙", "price": 15, "description": "中国现存最早的木结构建筑"}},
            {"id": "hukou_pubu", "type": "Attraction", "attributes": {"name": "壶口瀑布", "city": "临汾", "rating": 5, "type": "景点", "price": 100, "description": "中国第二大瀑布，世界上最大的黄色瀑布"}},
            {"id": "yaodian_miao", "type": "Attraction", "attributes": {"name": "尧庙", "city": "临汾", "rating": 4, "type": "景点", "price": 50, "description": "纪念尧帝的庙宇"}},
            {"id": "guandi_miao", "type": "Attraction", "attributes": {"name": "关帝庙", "city": "运城", "rating": 5, "type": "景点", "price": 60, "description": "中国最大的关帝庙，关公文化发源地"}},
            {"id": "yongle_gong", "type": "Attraction", "attributes": {"name": "永乐宫", "city": "运城", "rating": 5, "type": "景点", "price": 60, "description": "元代道教壁画艺术宝库"}},
            {"id": "guanque_tai", "type": "Attraction", "attributes": {"name": "鹳雀楼", "city": "运城", "rating": 5, "type": "景点", "price": 55, "description": "中国四大名楼之一"}},
            {"id": "taihang_daxia", "type": "Attraction", "attributes": {"name": "太行大峡谷", "city": "长治", "rating": 5, "type": "景点", "price": 100, "description": "太行山水精华，雄奇险秀"}},
            {"id": "huangshan_miao", "type": "Attraction", "attributes": {"name": "皇城相府", "city": "晋城", "rating": 5, "type": "景点", "price": 120, "description": "清代文渊阁大学士陈廷敬故居"}},

            # 美食
            {"id": "dao_xiao_mian", "type": "Food", "attributes": {"name": "刀削面", "city": "太原", "type": "面食", "price_range": "15-30元", "description": "山西最著名的面食，中国五大面食之一"}},
            {"id": "pingyao_beef", "type": "Food", "attributes": {"name": "平遥牛肉", "city": "平遥", "type": "特产", "price_range": "50-100元", "description": "国家地理标志保护产品，肉质鲜嫩，味道醇香"}},
            {"id": "lao_chen_cu", "type": "Food", "attributes": {"name": "山西老陈醋", "city": "太原", "type": "特产", "price_range": "10-50元", "description": "中国四大名醋之首，天下第一醋"}},
            {"id": "toutou", "type": "Food", "attributes": {"name": "头脑", "city": "太原", "type": "特色", "price_range": "30-50元", "description": "太原特色早点，滋补养身"}},
            {"id": "guoyou_ro", "type": "Food", "attributes": {"name": "过油肉", "type": "菜肴", "price_range": "40-60元", "description": "山西传统名菜，色泽金黄，外软里嫩"}},
            {"id": "wantuo", "type": "Food", "attributes": {"name": "碗托", "city": "平遥", "type": "小吃", "price_range": "10-20元", "description": "平遥特色小吃，口感爽滑"}},
            {"id": "taigu_bing", "type": "Food", "attributes": {"name": "太谷饼", "type": "点心", "price_range": "20-40元", "description": "晋中传统糕点，香甜酥软"}},
            {"id": "youmian_kaolaolao", "type": "Food", "attributes": {"name": "莜面栲栳栳", "type": "面食", "price_range": "25-45元", "description": "雁北特色面食，营养丰富"}},
            {"id": "suancai_lamian", "type": "Food", "attributes": {"name": "酸菜莜面鱼鱼", "type": "面食", "price_range": "20-35元", "description": "晋北特色，酸爽开胃"}},

            # 文化
            {"id": "jinshang_culture", "type": "Culture", "attributes": {"name": "晋商文化", "period": "明清两代", "description": "中国历史上三大商帮之一，创立票号制度", "related_attractions": ["qiaojiadayuan", "wangjiadayuan", "risheng_chang"]}},
            {"id": "fojiao_culture", "type": "Culture", "attributes": {"name": "佛教文化", "period": "北魏至今", "description": "五台山是中国佛教四大名山之首", "related_attractions": ["wutai_mountain", "foguang_si", "yungang_shiku"]}},
            {"id": "gongju_culture", "type": "Culture", "attributes": {"name": "关公文化", "period": "三国至今", "description": "关公是忠义仁勇的化身", "related_attractions": ["guandi_miao"]}},
            {"id": "yao_culture", "type": "Culture", "attributes": {"name": "尧文化", "period": "上古", "description": "尧都平阳，文明源头", "related_attractions": ["yaodian_miao"]}},
            {"id": "loess_culture", "type": "Culture", "attributes": {"name": "黄土文化", "period": "古代至今", "description": "黄土高原独特的民俗文化", "related_attractions": ["hukou_pubu", "yaodian_miao"]}],

            # 活动
            {"id": "pingyao_photo_festival", "type": "Event", "attributes": {"name": "平遥国际摄影大展", "date": "每年9月", "location": "平遥古城", "description": "世界知名的摄影艺术盛会"}},
            {"id": "datong_yungang_festival", "type": "Event", "attributes": {"name": "云冈文化旅游节", "date": "每年8月", "location": "大同", "description": "展示北魏文化和云冈石窟魅力"}},
            {"id": "jin_merchant_festival", "type": "Event", "attributes": {"name": "晋商文化节", "date": "每年10月", "location": "晋中", "description": "传承和弘扬晋商文化"}},
            {"id": "wutai_fo_festival", "type": "Event", "attributes": {"name": "五台山佛教文化节", "date": "每年8月", "location": "五台山", "description": "展示佛教文化和艺术"}}
        ]

        # 关系数据
        relationships = [
            # 城市-景点关系
            {"source": "jinci", "target": "taiyuan", "type": "located_in"},
            {"source": "shanxi_bowuguan", "target": "taiyuan", "type": "located_in"},
            {"source": "shuangta_si", "target": "taiyuan", "type": "located_in"},
            {"source": "mengshan_fo", "target": "taiyuan", "type": "located_in"},
            {"source": "yungang_shiku", "target": "datong", "type": "located_in"},
            {"source": "xuanxiao_si", "target": "datong", "type": "located_in"},
            {"source": "huayan_si", "target": "datong", "type": "located_in"},
            {"source": "jiulong_bi", "target": "datong", "type": "located_in"},
            {"source": "pingyao_gucheng", "target": "pingyao", "type": "located_in"},
            {"source": "risheng_chang", "target": "pingyao", "type": "located_in"},
            {"source": "qiaojiadayuan", "target": "jinzhong", "type": "located_in"},
            {"source": "wangjiadayuan", "target": "jinzhong", "type": "located_in"},
            {"source": "wutai_mountain", "target": "xinzhou", "type": "located_in"},
            {"source": "foguang_si", "target": "xinzhou", "type": "located_in"},
            {"source": "hukou_pubu", "target": "linfen", "type": "located_in"},
            {"source": "yaodian_miao", "target": "linfen", "type": "located_in"},
            {"source": "guandi_miao", "target": "yuncheng", "type": "located_in"},
            {"source": "yongle_gong", "target": "yuncheng", "type": "located_in"},
            {"source": "guanque_tai", "target": "yuncheng", "type": "located_in"},
            {"source": "taihang_daxia", "target": "changzhi", "type": "located_in"},
            {"source": "huangshan_miao", "target": "jincheng", "type": "located_in"},

            # 城市-美食关系
            {"source": "dao_xiao_mian", "target": "taiyuan", "type": "specialty_food"},
            {"source": "lao_chen_cu", "target": "taiyuan", "type": "specialty_food"},
            {"source": "toutou", "target": "taiyuan", "type": "specialty_food"},
            {"source": "guoyou_ro", "target": "taiyuan", "type": "specialty_food"},
            {"source": "pingyao_beef", "target": "pingyao", "type": "specialty_food"},
            {"source": "wantuo", "target": "pingyao", "type": "specialty_food"},
            {"source": "taigu_bing", "target": "jinzhong", "type": "specialty_food"},
            {"source": "youmian_kaolaolao", "target": "xinzhou", "type": "specialty_food"},
            {"source": "suancai_lamian", "target": "xinzhou", "type": "specialty_food"},

            # 城市-景点著名关系
            {"source": "taiyuan", "target": "jinci", "type": "famous_for"},
            {"source": "datong", "target": "yungang_shiku", "type": "famous_for"},
            {"source": "pingyao", "target": "pingyao_gucheng", "type": "famous_for"},
            {"source": "jinzhong", "target": "qiaojiadayuan", "type": "famous_for"},
            {"source": "xinzhou", "target": "wutai_mountain", "type": "famous_for"},
            {"source": "linfen", "target": "hukou_pubu", "type": "famous_for"},
            {"source": "yuncheng", "target": "guandi_miao", "type": "famous_for"},

            # 景点-文化关系
            {"source": "qiaojiadayuan", "target": "jinshang_culture", "type": "related_culture"},
            {"source": "wangjiadayuan", "target": "jinshang_culture", "type": "related_culture"},
            {"source": "risheng_chang", "target": "jinshang_culture", "type": "related_culture"},
            {"source": "wutai_mountain", "target": "fojiao_culture", "type": "related_culture"},
            {"source": "foguang_si", "target": "fojiao_culture", "type": "related_culture"},
            {"source": "yungang_shiku", "target": "fojiao_culture", "type": "related_culture"},
            {"source": "guandi_miao", "target": "gongju_culture", "type": "related_culture"},
            {"source": "yaodian_miao", "target": "yao_culture", "type": "related_culture"},

            # 景点附近关系
            {"source": "jinci", "target": "mengshan_fo", "type": "nearby"},
            {"source": "yungang_shiku", "target": "xuanxiao_si", "type": "nearby"},
            {"source": "pingyao_gucheng", "target": "risheng_chang", "type": "nearby"},
            {"source": "qiaojiadayuan", "target": "pingyao_gucheng", "type": "nearby"},
            {"source": "hukou_pubu", "target": "yaodian_miao", "type": "nearby"},

            # 活动-城市关系
            {"source": "pingyao_photo_festival", "target": "pingyao", "type": "located_in"},
            {"source": "datong_yungang_festival", "target": "datong", "type": "located_in"},
            {"source": "jin_merchant_festival", "target": "jinzhong", "type": "located_in"},
            {"source": "wutai_fo_festival", "target": "xinzhou", "type": "located_in"},
        ]

        # 批量添加实体
        for entity in entities:
            self.add_entity(
                entity_id=entity["id"],
                entity_type=entity["type"],
                attributes=entity["attributes"]
            )

        # 批量添加关系
        for rel in relationships:
            self.add_relationship(
                source=rel["source"],
                target=rel["target"],
                relation_type=rel["type"]
            )

        logger.info(f"[知识图谱] 初始化完成: {len(self._entities)} 个实体, {len(self._relationships)} 个关系")

    # ========== 实体管理 ==========

    def add_entity(self, entity_id: str, entity_type: str, attributes: Dict[str, Any]) -> None:
        """
        添加实体

        Args:
            entity_id: 实体ID
            entity_type: 实体类型
            attributes: 实体属性
        """
        entity = {
            "id": entity_id,
            "type": entity_type,
            "attributes": attributes,
            "created_at": datetime.now().isoformat()
        }

        self._entities[entity_id] = entity

        if NETWORKX_AVAILABLE and self.graph:
            self.graph.add_node(entity_id, **entity)

        logger.debug(f"[知识图谱] 添加实体: {entity_id} ({entity_type})")

    def get_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """
        获取实体

        Args:
            entity_id: 实体ID

        Returns:
            实体信息，不存在返回None
        """
        return self._entities.get(entity_id)

    def update_entity(self, entity_id: str, attributes: Dict[str, Any]) -> None:
        """
        更新实体属性

        Args:
            entity_id: 实体ID
            attributes: 新属性
        """
        if entity_id in self._entities:
            self._entities[entity_id]["attributes"].update(attributes)
            self._entities[entity_id]["updated_at"] = datetime.now().isoformat()

            if NETWORKX_AVAILABLE and self.graph and entity_id in self.graph.nodes:
                for key, value in attributes.items():
                    self.graph.nodes[entity_id][key] = value

            logger.debug(f"[知识图谱] 更新实体: {entity_id}")

    def delete_entity(self, entity_id: str) -> None:
        """
        删除实体

        Args:
            entity_id: 实体ID
        """
        if entity_id in self._entities:
            del self._entities[entity_id]

            # 删除相关关系
            self._relationships = [
                r for r in self._relationships
                if r["source"] != entity_id and r["target"] != entity_id
            ]

            if NETWORKX_AVAILABLE and self.graph and entity_id in self.graph.nodes:
                self.graph.remove_node(entity_id)

            logger.debug(f"[知识图谱] 删除实体: {entity_id}")

    def get_entities_by_type(self, entity_type: str) -> List[Dict[str, Any]]:
        """
        按类型获取实体

        Args:
            entity_type: 实体类型

        Returns:
            实体列表
        """
        return [
            entity for entity in self._entities.values()
            if entity["type"] == entity_type
        ]

    # ========== 关系管理 ==========

    def add_relationship(
        self,
        source: str,
        target: str,
        relation_type: str,
        attributes: Dict[str, Any] = None
    ) -> None:
        """
        添加关系

        Args:
            source: 源实体ID
            target: 目标实体ID
            relation_type: 关系类型
            attributes: 关系属性
        """
        relation = {
            "source": source,
            "target": target,
            "type": relation_type,
            "attributes": attributes or {},
            "created_at": datetime.now().isoformat()
        }

        # 检查关系是否已存在
        exists = any(
            r["source"] == source and r["target"] == target and r["type"] == relation_type
            for r in self._relationships
        )

        if not exists:
            self._relationships.append(relation)

            if NETWORKX_AVAILABLE and self.graph:
                source_entity = self._entities.get(source, {})
                target_entity = self._entities.get(target, {})
                self.graph.add_edge(
                    source, target,
                    relation_type=relation_type,
                    **(attributes or {})
                )

            logger.debug(f"[知识图谱] 添加关系: {source} -> {target} ({relation_type})")

    def get_relationships(self, entity_id: str) -> List[Dict[str, Any]]:
        """
        获取实体的所有关系

        Args:
            entity_id: 实体ID

        Returns:
            关系列表
        """
        return [
            r for r in self._relationships
            if r["source"] == entity_id or r["target"] == entity_id
        ]

    def delete_relationship(self, source: str, target: str, relation_type: str) -> None:
        """
        删除关系

        Args:
            source: 源实体ID
            target: 目标实体ID
            relation_type: 关系类型
        """
        self._relationships = [
            r for r in self._relationships
            if not (r["source"] == source and r["target"] == target and r["type"] == relation_type)
        ]

        if NETWORKX_AVAILABLE and self.graph and self.graph.has_edge(source, target):
            self.graph.remove_edge(source, target)

        logger.debug(f"[知识图谱] 删除关系: {source} -> {target} ({relation_type})")

    # ========== 图查询 ==========

    def find_path(self, source: str, target: str, max_depth: int = 3) -> List[str]:
        """
        查找两个实体之间的路径

        Args:
            source: 源实体ID
            target: 目标实体ID
            max_depth: 最大深度

        Returns:
            路径节点ID列表
        """
        if NETWORKX_AVAILABLE and self.graph:
            try:
                if self.graph.has_edge(source, target):
                    return [source, target]

                # 使用BFS查找最短路径
                path = nx.shortest_path(self.graph, source, target)
                return path[:max_depth + 1] if len(path) <= max_depth + 1 else []
            except (nx.NodeNotFound, nx.NetworkXNoPath):
                pass

        # Fallback: 简单的BFS查找
        from collections import deque

        queue = deque([(source, [source])])
        visited = {source}

        while queue:
            node, path = queue.popleft()

            if len(path) > max_depth + 1:
                continue

            if node == target:
                return path

            # 获取邻居
            neighbors = self._get_neighbors(node)
            for neighbor in neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return []

    def find_neighbors(self, entity_id: str, depth: int = 1) -> List[Dict[str, Any]]:
        """
        查找邻居节点

        Args:
            entity_id: 实体ID
            depth: 查找深度

        Returns:
            邻居实体列表
        """
        result = []
        visited = {entity_id}

        if NETWORKX_AVAILABLE and self.graph:
            try:
                # 获取指定深度的邻居
                for node, dist in nx.single_source_shortest_path_length(
                    self.graph, entity_id, cutoff=depth
                ).items():
                    if node != entity_id and node not in visited:
                        visited.add(node)
                        entity = self._entities.get(node)
                        if entity:
                            result.append({
                                **entity,
                                "distance": dist
                            })
            except nx.NodeNotFound:
                pass
        else:
            # Fallback: 手动遍历
            current_level = {entity_id}
            for d in range(depth):
                next_level = set()
                for node in current_level:
                    neighbors = self._get_neighbors(node)
                    for neighbor in neighbors:
                        if neighbor not in visited:
                            visited.add(neighbor)
                            next_level.add(neighbor)
                            entity = self._entities.get(neighbor)
                            if entity:
                                result.append({
                                    **entity,
                                    "distance": d + 1
                                })
                current_level = next_level

        return result

    def get_related_knowledge(
        self,
        entity_id: str,
        relation_types: List[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取相关知识

        Args:
            entity_id: 实体ID
            relation_types: 关系类型筛选

        Returns:
            相关知识列表
        """
        relationships = self.get_relationships(entity_id)

        if relation_types:
            relationships = [r for r in relationships if r["type"] in relation_types]

        result = []
        for rel in relationships:
            other_id = rel["target"] if rel["source"] == entity_id else rel["source"]
            entity = self._entities.get(other_id)
            if entity:
                result.append({
                    "entity": entity,
                    "relationship": rel
                })

        return result

    def _get_neighbors(self, entity_id: str) -> List[str]:
        """获取邻居节点ID列表"""
        neighbors = []
        for rel in self._relationships:
            if rel["source"] == entity_id:
                neighbors.append(rel["target"])
            elif rel["target"] == entity_id:
                neighbors.append(rel["source"])
        return neighbors

    # ========== 数据导出 ==========

    def to_json(self) -> Dict[str, Any]:
        """
        导出为JSON格式

        Returns:
            JSON格式的图谱数据
        """
        return {
            "entities": list(self._entities.values()),
            "relationships": self._relationships,
            "metadata": {
                "entity_count": len(self._entities),
                "relationship_count": len(self._relationships),
                "entity_types": list(set(e["type"] for e in self._entities.values())),
                "export_time": datetime.now().isoformat()
            }
        }

    def to_d3_format(self) -> Dict[str, Any]:
        """
        导出为D3.js可视化格式

        Returns:
            D3.js格式的图谱数据
        """
        nodes = []
        links = []

        for entity in self._entities.values():
            nodes.append({
                "id": entity["id"],
                "name": entity["attributes"].get("name", entity["id"]),
                "type": entity["type"],
                "group": self._get_entity_type_index(entity["type"])
            })

        for rel in self._relationships:
            links.append({
                "source": rel["source"],
                "target": rel["target"],
                "type": rel["type"],
                "label": self.RELATIONSHIP_TYPES.get(rel["type"], rel["type"])
            })

        return {
            "nodes": nodes,
            "links": links,
            "metadata": {
                "node_count": len(nodes),
                "link_count": len(links)
            }
        }

    def _get_entity_type_index(self, entity_type: str) -> int:
        """获取实体类型对应的分组索引"""
        types = list(self.ENTITY_TYPES.keys())
        return types.index(entity_type) if entity_type in types else 0

    def get_statistics(self) -> Dict[str, Any]:
        """
        获取图谱统计信息

        Returns:
            统计信息
        """
        entity_type_counts = {}
        for entity in self._entities.values():
            etype = entity["type"]
            entity_type_counts[etype] = entity_type_counts.get(etype, 0) + 1

        relationship_type_counts = {}
        for rel in self._relationships:
            rtype = rel["type"]
            relationship_type_counts[rtype] = relationship_type_counts.get(rtype, 0) + 1

        return {
            "entity_count": len(self._entities),
            "relationship_count": len(self._relationships),
            "entity_type_counts": entity_type_counts,
            "relationship_type_counts": relationship_type_counts,
            "entity_types": list(self.ENTITY_TYPES.keys()),
            "relationship_types": list(self.RELATIONSHIP_TYPES.keys())
        }


# 全局单例
_kg_service: Optional[KnowledgeGraphService] = None


def get_knowledge_graph_service() -> KnowledgeGraphService:
    """获取知识图谱服务单例"""
    global _kg_service
    if _kg_service is None:
        _kg_service = KnowledgeGraphService()
    return _kg_service
