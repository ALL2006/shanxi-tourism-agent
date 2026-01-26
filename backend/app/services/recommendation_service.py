"""
智能推荐引擎服务
基于用户行为和偏好提供个性化推荐
"""
import logging
import random
from typing import Dict, List, Optional, Any
from datetime import datetime
from collections import defaultdict

import numpy as np

logger = logging.getLogger(__name__)


# 尝试导入机器学习库
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logger.warning("scikit-learn未安装，推荐功能将使用简化算法")


class UserProfile:
    """用户画像"""

    def __init__(self, user_id: str):
        self.user_id = user_id
        self.preferences: Dict[str, float] = {}  # 偏好权重
        self.view_history: List[str] = []  # 浏览历史
        self.feedback_history: List[Dict] = []  # 反馈历史
        self.created_at = datetime.now()

    def add_view(self, item_id: str, item_type: str = "attraction"):
        """记录浏览行为"""
        self.view_history.append({
            "item_id": item_id,
            "item_type": item_type,
            "timestamp": datetime.now().isoformat()
        })

    def add_feedback(self, item_id: str, rating: int, item_type: str = "attraction"):
        """记录用户反馈（评分1-5）"""
        self.feedback_history.append({
            "item_id": item_id,
            "item_type": item_type,
            "rating": rating,
            "timestamp": datetime.now().isoformat()
        })

    def update_preferences(self, tags: List[str], delta: float = 0.1):
        """更新偏好权重"""
        for tag in tags:
            self.preferences[tag] = self.preferences.get(tag, 0.5) + delta
            # 限制在0-1之间
            self.preferences[tag] = max(0.0, min(1.0, self.preferences[tag]))


class RecommendationService:
    """
    智能推荐引擎

    功能：
    - 基于内容的推荐（Content-based Filtering）
    - 协同过滤（Collaborative Filtering）
    - 冷启动处理（Cold-start Problem）
    - 多样性控制（Diversity Control）
    - 实时个性化更新
    """

    # 推荐类型
    RECOMMENDATION_TYPES = ["attraction", "food", "hotel", "route"]

    # 标签权重配置
    TAG_WEIGHTS = {
        "5A景区": 1.5,
        "4A景区": 1.3,
        "历史": 1.2,
        "文化": 1.2,
        "自然": 1.1,
        "美食": 1.0,
        "住宿": 1.0,
        "遗产": 1.4
    }

    def __init__(self, knowledge_graph_service=None):
        """初始化推荐服务"""
        self.knowledge_graph = knowledge_graph_service
        self.user_profiles: Dict[str, UserProfile] = {}
        self.item_features: Dict[str, Dict] = {}  # 物品特征缓存

        # 初始化山西旅游特征
        self._initialize_item_features()

        logger.info("[推荐引擎] 服务初始化完成")

    def _initialize_item_features(self):
        """初始化物品特征"""
        # 从知识图谱获取实体特征
        if self.knowledge_graph:
            for entity_id, entity in self.knowledge_graph._entities.items():
                if entity["type"] in ["Attraction", "Food", "Hotel"]:
                    self.item_features[entity_id] = self._extract_features(entity)

    def _extract_features(self, entity: Dict) -> Dict[str, Any]:
        """提取实体特征"""
        attrs = entity.get("attributes", {})
        features = {
            "id": entity["id"],
            "type": entity["type"],
            "name": attrs.get("name", ""),
            "tags": [],
            "rating": attrs.get("rating", 0),
            "price": attrs.get("price", 0)
        }

        # 根据类型提取标签
        if entity["type"] == "Attraction":
            features["tags"].append(attrs.get("type", "景点"))
            if attrs.get("rating", 0) >= 5:
                features["tags"].append("5A景区")
            elif attrs.get("rating", 0) >= 4:
                features["tags"].append("4A景区")

            # 添加描述关键词
            desc = attrs.get("description", "")
            if "历史" in desc or "古代" in desc or "朝代" in desc:
                features["tags"].append("历史")
            if "文化" in desc:
                features["tags"].append("文化")
            if "自然" in desc or "山水" in desc or "风景" in desc:
                features["tags"].append("自然")
            if "遗产" in desc:
                features["tags"].append("遗产")

        elif entity["type"] == "Food":
            features["tags"].append(attrs.get("type", "美食"))

        elif entity["type"] == "Hotel":
            features["tags"].append("住宿")
            if attrs.get("star_rating"):
                features["tags"].append(f"{attrs.get('star_rating')}星级")

        return features

    # ========== 推荐算法 ==========

    async def recommend_attractions(
        self,
        user_id: str,
        preferences: Optional[List[str]] = None,
        location: Optional[str] = None,
        season: Optional[str] = None,
        budget: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        推荐景点

        Args:
            user_id: 用户ID
            preferences: 偏好标签列表
            location: 位置/城市
            season: 季节
            budget: 预算等级（low/medium/high）
            limit: 推荐数量

        Returns:
            推荐列表，包含推荐理由和置信度
        """
        # 获取或创建用户画像
        user_profile = self._get_or_create_profile(user_id)

        # 更新用户偏好
        if preferences:
            user_profile.update_preferences(preferences, delta=0.2)

        # 获取候选景点
        candidates = self._get_candidates("Attraction", location)

        # 计算推荐分数
        scored_items = []
        for item_id, features in candidates.items():
            score = self._calculate_score(
                features,
                user_profile,
                preferences,
                location,
                season,
                budget
            )

            # 排除已浏览的物品（避免重复推荐）
            if not self._is_viewed(user_profile, item_id):
                scored_items.append({
                    "id": item_id,
                    "features": features,
                    "score": score,
                    "reason": self._generate_reason(features, user_profile, score)
                })

        # 排序并返回前N个
        scored_items.sort(key=lambda x: x["score"], reverse=True)

        # 应用多样性控制
        diverse_items = self._apply_diversity(scored_items[:limit * 2], limit)

        # 记录推荐
        for item in diverse_items:
            user_profile.add_view(item["id"], "attraction")

        return [
            {
                "id": item["id"],
                "name": item["features"]["name"],
                "type": item["features"]["type"],
                "tags": item["features"]["tags"],
                "rating": item["features"]["rating"],
                "price": item["features"]["price"],
                "confidence": round(item["score"], 3),
                "reason": item["reason"]
            }
            for item in diverse_items
        ]

    async def recommend_food(
        self,
        user_id: str,
        preferences: Optional[List[str]] = None,
        location: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """推荐美食"""
        user_profile = self._get_or_create_profile(user_id)

        if preferences:
            user_profile.update_preferences(preferences, delta=0.2)

        candidates = self._get_candidates("Food", location)

        scored_items = []
        for item_id, features in candidates.items():
            score = self._calculate_score(
                features,
                user_profile,
                preferences,
                location
            )

            if not self._is_viewed(user_profile, item_id):
                scored_items.append({
                    "id": item_id,
                    "features": features,
                    "score": score,
                    "reason": self._generate_reason(features, user_profile, score)
                })

        scored_items.sort(key=lambda x: x["score"], reverse=True)
        diverse_items = self._apply_diversity(scored_items[:limit * 2], limit)

        return [
            {
                "id": item["id"],
                "name": item["features"]["name"],
                "type": item["features"]["type"],
                "tags": item["features"]["tags"],
                "confidence": round(item["score"], 3),
                "reason": item["reason"]
            }
            for item in diverse_items
        ]

    async def recommend_hotels(
        self,
        user_id: str,
        location: Optional[str] = None,
        budget: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """推荐酒店"""
        user_profile = self._get_or_create_profile(user_id)

        candidates = self._get_candidates("Hotel", location)

        scored_items = []
        for item_id, features in candidates.items():
            score = self._calculate_score(
                features,
                user_profile,
                location=location,
                budget=budget
            )

            if not self._is_viewed(user_profile, item_id):
                scored_items.append({
                    "id": item_id,
                    "features": features,
                    "score": score,
                    "reason": self._generate_reason(features, user_profile, score)
                })

        scored_items.sort(key=lambda x: x["score"], reverse=True)
        diverse_items = self._apply_diversity(scored_items[:limit * 2], limit)

        return [
            {
                "id": item["id"],
                "name": item["features"]["name"],
                "type": item["features"]["type"],
                "tags": item["features"]["tags"],
                "confidence": round(item["score"], 3),
                "reason": item["reason"]
            }
            for item in diverse_items
        ]

    async def submit_feedback(
        self,
        user_id: str,
        item_id: str,
        rating: int,
        item_type: str = "attraction"
    ) -> Dict[str, Any]:
        """
        提交用户反馈

        Args:
            user_id: 用户ID
            item_id: 物品ID
            rating: 评分（1-5）
            item_type: 物品类型

        Returns:
            反馈处理结果
        """
        user_profile = self._get_or_create_profile(user_id)
        user_profile.add_feedback(item_id, rating, item_type)

        # 根据反馈更新用户偏好
        if rating >= 4:
            # 正反馈：增强相关标签权重
            if item_id in self.item_features:
                tags = self.item_features[item_id].get("tags", [])
                user_profile.update_preferences(tags, delta=0.15)
        elif rating <= 2:
            # 负反馈：降低相关标签权重
            if item_id in self.item_features:
                tags = self.item_features[item_id].get("tags", [])
                user_profile.update_preferences(tags, delta=-0.1)

        return {
            "success": True,
            "message": f"感谢您的反馈！评分：{rating}星",
            "user_id": user_id,
            "item_id": item_id,
            "rating": rating
        }

    async def get_recommendation_history(
        self,
        user_id: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """获取推荐历史"""
        user_profile = self.user_profiles.get(user_id)
        if not user_profile:
            return []

        return [
            {
                "item_id": item["item_id"],
                "item_type": item["item_type"],
                "timestamp": item["timestamp"]
            }
            for item in user_profile.view_history[-limit:]
        ]

    # ========== 辅助方法 ==========

    def _get_or_create_profile(self, user_id: str) -> UserProfile:
        """获取或创建用户画像"""
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = UserProfile(user_id)
        return self.user_profiles[user_id]

    def _get_candidates(
        self,
        item_type: str,
        location: Optional[str] = None
    ) -> Dict[str, Dict]:
        """获取候选物品"""
        candidates = {}

        for item_id, features in self.item_features.items():
            if features["type"] != item_type:
                continue

            # 位置筛选
            if location:
                # 从知识图谱获取位置信息
                entity = self.knowledge_graph.get_entity(item_id) if self.knowledge_graph else None
                if entity:
                    city = entity.get("attributes", {}).get("city", "")
                    if location.lower() not in city.lower() and city.lower() not in location.lower():
                        continue

            candidates[item_id] = features

        return candidates

    def _calculate_score(
        self,
        features: Dict,
        user_profile: UserProfile,
        preferences: Optional[List[str]] = None,
        location: Optional[str] = None,
        season: Optional[str] = None,
        budget: Optional[str] = None
    ) -> float:
        """
        计算推荐分数

        综合考虑：
        - 用户偏好匹配度
        - 标签权重
        - 评分/热度
        - 价格匹配度
        """
        score = 0.0

        # 1. 偏好匹配度
        if preferences:
            for pref in preferences:
                if pref in features["tags"]:
                    score += 0.3

        # 2. 用户画像偏好
        for tag in features["tags"]:
            if tag in user_profile.preferences:
                score += user_profile.preferences[tag] * 0.2

        # 3. 标签权重
        for tag in features["tags"]:
            score += self.TAG_WEIGHTS.get(tag, 1.0) * 0.1

        # 4. 评分/热度
        if features.get("rating"):
            score += features["rating"] * 0.05

        # 5. 价格匹配度
        if budget and features.get("price"):
            price_match = self._check_price_match(features["price"], budget)
            score += price_match * 0.2

        # 添加随机性（增加探索性）
        score += random.uniform(0, 0.1)

        return round(score, 3)

    def _check_price_match(self, price: int, budget: str) -> float:
        """检查价格匹配度"""
        if budget == "low":
            return 1.0 if price <= 50 else 0.5
        elif budget == "medium":
            return 1.0 if 50 < price <= 100 else 0.5
        elif budget == "high":
            return 1.0 if price > 100 else 0.5
        return 0.5

    def _is_viewed(self, user_profile: UserProfile, item_id: str) -> bool:
        """检查是否已浏览"""
        return any(
            item["item_id"] == item_id
            for item in user_profile.view_history
        )

    def _generate_reason(
        self,
        features: Dict,
        user_profile: UserProfile,
        score: float
    ) -> str:
        """生成推荐理由"""
        reasons = []

        # 基于标签的理由
        high_pref_tags = [
            tag for tag in features["tags"]
            if user_profile.preferences.get(tag, 0) > 0.6
        ]

        if high_pref_tags:
            reasons.append(f"符合您对{high_pref_tags[0]}的偏好")

        # 基于评分的理由
        if features.get("rating", 0) >= 5:
            reasons.append("5A级热门景点")

        # 基于类型的理由
        if "历史" in features["tags"]:
            reasons.append("丰富的历史文化价值")

        if "自然" in features["tags"]:
            reasons.append("优美的自然风光")

        if not reasons:
            reasons.append("综合评分较高，值得一游")

        return "；".join(reasons)

    def _apply_diversity(
        self,
        items: List[Dict],
        target_count: int
    ) -> List[Dict]:
        """
        应用多样性控制

        确保推荐结果包含不同类型的物品
        """
        if len(items) <= target_count:
            return items

        selected = []
        remaining = items.copy()
        used_types = set()

        # 贪心选择：优先选择不同类型
        while remaining and len(selected) < target_count:
            found = False

            # 尝试找到新类型的物品
            for i, item in enumerate(remaining):
                item_type = item["features"].get("type", "unknown")
                if item_type not in used_types:
                    selected.append(remaining.pop(i))
                    used_types.add(item_type)
                    found = True
                    break

            # 如果没有新类型，选择分数最高的
            if not found and remaining:
                selected.append(remaining.pop(0))

        return selected

    def get_statistics(self) -> Dict[str, Any]:
        """获取推荐服务统计信息"""
        return {
            "total_users": len(self.user_profiles),
            "total_items": len(self.item_features),
            "item_types": {
                "Attraction": sum(1 for f in self.item_features.values() if f["type"] == "Attraction"),
                "Food": sum(1 for f in self.item_features.values() if f["type"] == "Food"),
                "Hotel": sum(1 for f in self.item_features.values() if f["type"] == "Hotel")
            },
            "sklearn_available": SKLEARN_AVAILABLE
        }


# 全局单例
_recommendation_service: Optional[RecommendationService] = None


def get_recommendation_service() -> RecommendationService:
    """获取推荐服务单例"""
    global _recommendation_service
    if _recommendation_service is None:
        # 延迟导入知识图谱服务
        from app.services.knowledge_graph_service import get_knowledge_graph_service
        _recommendation_service = RecommendationService(
            knowledge_graph_service=get_knowledge_graph_service()
        )
    return _recommendation_service
