"""
预测分析服务
提供客流量、收入预测和趋势分析
"""
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict
import random

import numpy as np

logger = logging.getLogger(__name__)

# 尝试导入统计分析库
try:
    from scipy import stats
    from sklearn.linear_model import LinearRegression
    SCIPY_SKLEARN_AVAILABLE = True
except ImportError:
    SCIPY_SKLEARN_AVAILABLE = False
    logger.warning("scipy/sklearn未安装，预测功能将使用简化算法")


class TimeSeriesData:
    """时间序列数据"""

    def __init__(self):
        self.data: Dict[str, List[float]] = defaultdict(list)
        self.timestamps: Dict[str, List[datetime]] = defaultdict(list)

    def add_point(self, key: str, value: float, timestamp: datetime = None):
        """添加数据点"""
        if timestamp is None:
            timestamp = datetime.now()
        self.data[key].append(value)
        self.timestamps[key].append(timestamp)

    def get_values(self, key: str) -> List[float]:
        """获取指定键的值列表"""
        return self.data.get(key, [])

    def get_latest(self, key: str, n: int = 30) -> List[float]:
        """获取最近N个值"""
        values = self.data.get(key, [])
        return values[-n:] if len(values) >= n else values


class PredictionModel:
    """预测模型基类"""

    def __init__(self, name: str):
        self.name = name
        self.trained = False

    def train(self, data: List[float]) -> None:
        """训练模型"""
        raise NotImplementedError

    def predict(self, steps: int) -> List[float]:
        """预测未来值"""
        raise NotImplementedError


class LinearTrendModel(PredictionModel):
    """线性趋势模型"""

    def __init__(self):
        super().__init__("LinearTrend")
        self.slope = 0
        self.intercept = 0

    def train(self, data: List[float]) -> None:
        """训练线性模型"""
        if len(data) < 2:
            return

        x = np.arange(len(data))
        y = np.array(data)

        if SCIPY_SKLEARN_AVAILABLE:
            # 使用sklearn进行线性回归
            model = LinearRegression()
            model.fit(x.reshape(-1, 1), y)
            self.slope = model.coef_[0]
            self.intercept = model.intercept_
        else:
            # 简单的线性拟合
            n = len(data)
            sum_x = n * (n - 1) / 2
            sum_y = sum(data)
            sum_xy = sum(i * data[i] for i in range(n))
            sum_x2 = sum(i * i for i in range(n))

            self.slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
            self.intercept = (sum_y - self.slope * sum_x) / n

        self.trained = True

    def predict(self, steps: int) -> List[float]:
        """预测未来值"""
        if not self.trained:
            return []

        predictions = []
        last_x = len(self.data) if hasattr(self, 'data') else 0

        for i in range(1, steps + 1):
            pred = self.slope * (last_x + i) + self.intercept
            predictions.append(max(0, pred))  # 确保非负

        return predictions


class MovingAverageModel(PredictionModel):
    """移动平均模型"""

    def __init__(self, window: int = 7):
        super().__init__("MovingAverage")
        self.window = window
        self.last_avg = 0

    def train(self, data: List[float]) -> None:
        """计算移动平均"""
        if len(data) >= self.window:
            self.last_avg = sum(data[-self.window:]) / self.window
        elif data:
            self.last_avg = sum(data) / len(data)
        self.trained = True

    def predict(self, steps: int) -> List[float]:
        """使用移动平均预测"""
        if not self.trained:
            return []

        # 添加一些随机波动
        predictions = []
        for _ in range(steps):
            noise = random.gauss(0, self.last_avg * 0.1)
            pred = max(0, self.last_avg + noise)
            predictions.append(pred)

        return predictions


class PredictionService:
    """
    预测分析服务

    功能：
    - 客流量预测（7天/30天/90天）
    - 收入预测分析
    - 趋势分析（上升/下降/平稳）
    - 异常检测
    - 置信区间计算
    """

    # 山西主要城市
    CITIES = [
        "太原", "大同", "平遥", "晋中", "忻州",
        "临汾", "运城", "晋城", "长治", "朔州", "阳泉", "吕梁"
    ]

    # 主要景点
    ATTRACTIONS = [
        "晋祠", "云冈石窟", "平遥古城", "五台山",
        "壶口瀑布", "乔家大院", "皇城相府", "鹳雀楼"
    ]

    def __init__(self):
        """初始化预测服务"""
        self.time_series = TimeSeriesData()
        self.models: Dict[str, PredictionModel] = {}

        # 初始化历史数据
        self._initialize_historical_data()

        # 训练模型
        self._train_models()

        logger.info("[预测服务] 服务初始化完成")

    def _initialize_historical_data(self):
        """初始化历史数据（模拟数据）"""
        base_date = datetime.now() - timedelta(days=365)

        for city in self.CITIES:
            # 为每个城市生成历史客流量数据
            base_traffic = random.randint(5000, 30000)

            for i in range(365):
                date = base_date + timedelta(days=i)

                # 添加季节性和随机性
                seasonal = self._get_seasonal_factor(date.month)
                weekly = 1.2 if date.weekday() < 5 else 0.8  # 工作日vs周末
                noise = random.uniform(0.8, 1.2)

                traffic = base_traffic * seasonal * weekly * noise
                revenue = traffic * random.uniform(100, 300)  # 人均消费

                self.time_series.add_point(f"{city}_traffic", traffic, date)
                self.time_series.add_point(f"{city}_revenue", revenue, date)

        logger.info("[预测服务] 历史数据初始化完成")

    def _get_seasonal_factor(self, month: int) -> float:
        """获取季节系数"""
        # 旅游旺季：4-5月（春季）、7-8月（暑期）、10月（国庆）
        if month in [4, 5, 7, 8, 10]:
            return 1.5
        elif month in [3, 6, 9]:
            return 1.2
        elif month in [11, 12, 1, 2]:  # 冬季淡季
            return 0.7
        else:
            return 1.0

    def _train_models(self):
        """训练预测模型"""
        for city in self.CITIES:
            # 客流量模型
            traffic_data = self.time_series.get_values(f"{city}_traffic")
            if len(traffic_data) >= 30:
                ma_model = MovingAverageModel(window=7)
                ma_model.train(traffic_data)
                self.models[f"{city}_traffic"] = ma_model

            # 收入模型
            revenue_data = self.time_series.get_values(f"{city}_revenue")
            if len(revenue_data) >= 30:
                ma_model = MovingAverageModel(window=7)
                ma_model.train(revenue_data)
                self.models[f"{city}_revenue"] = ma_model

        logger.info(f"[预测服务] 模型训练完成: {len(self.models)} 个模型")

    # ========== 预测方法 ==========

    async def predict_traffic(
        self,
        city: Optional[str] = None,
        days: int = 7
    ) -> Dict[str, Any]:
        """
        预测客流量

        Args:
            city: 城市名称（None表示全省）
            days: 预测天数（7/30/90）

        Returns:
            预测结果，包含预测值、置信区间、趋势
        """
        if city and city not in self.CITIES:
            city = "太原"  # 默认城市

        predictions = []
        dates = []
        base_date = datetime.now()

        # 获取预测数据
        if city:
            # 单个城市预测
            model_key = f"{city}_traffic"
            model = self.models.get(model_key)

            if model:
                pred_values = model.predict(days)

                # 计算置信区间
                historical = self.time_series.get_latest(model_key, 30)
                std = np.std(historical) if len(historical) > 0 else 0

                for i, pred in enumerate(pred_values):
                    date = base_date + timedelta(days=i + 1)
                    dates.append(date.strftime("%Y-%m-%d"))
                    predictions.append({
                        "date": date.strftime("%Y-%m-%d"),
                        "predicted": round(pred, 0),
                        "lower": round(max(0, pred - 1.96 * std), 0),
                        "upper": round(pred + 1.96 * std, 0)
                    })

                # 计算趋势
                trend = self._calculate_trend([p["predicted"] for p in predictions])
            else:
                trend = "unknown"
        else:
            # 全省汇总预测
            for i in range(days):
                date = base_date + timedelta(days=i + 1)
                dates.append(date.strftime("%Y-%m-%d"))

                daily_total = 0
                for c in self.CITIES:
                    model_key = f"{c}_traffic"
                    model = self.models.get(model_key)
                    if model:
                        preds = model.predict(days)
                        if i < len(preds):
                            daily_total += preds[i]

                predictions.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "predicted": round(daily_total, 0),
                    "lower": round(daily_total * 0.85, 0),
                    "upper": round(daily_total * 1.15, 0)
                })

            trend = self._calculate_trend([p["predicted"] for p in predictions])

        return {
            "city": city or "全省",
            "days": days,
            "trend": trend,
            "predictions": predictions,
            "total": sum(p["predicted"] for p in predictions),
            "average": round(np.mean([p["predicted"] for p in predictions]), 0) if predictions else 0,
            "generated_at": datetime.now().isoformat()
        }

    async def predict_revenue(
        self,
        city: Optional[str] = None,
        days: int = 7
    ) -> Dict[str, Any]:
        """预测收入"""
        if city and city not in self.CITIES:
            city = "太原"

        predictions = []
        base_date = datetime.now()

        if city:
            model_key = f"{city}_revenue"
            model = self.models.get(model_key)

            if model:
                pred_values = model.predict(days)
                historical = self.time_series.get_latest(model_key, 30)
                std = np.std(historical) if len(historical) > 0 else 0

                for i, pred in enumerate(pred_values):
                    date = base_date + timedelta(days=i + 1)
                    predictions.append({
                        "date": date.strftime("%Y-%m-%d"),
                        "predicted": round(pred, 2),
                        "lower": round(max(0, pred - 1.96 * std), 2),
                        "upper": round(pred + 1.96 * std, 2)
                    })

                trend = self._calculate_trend([p["predicted"] for p in predictions])
            else:
                trend = "unknown"
        else:
            # 全省汇总
            for i in range(days):
                date = base_date + timedelta(days=i + 1)
                daily_total = 0
                for c in self.CITIES:
                    model_key = f"{c}_revenue"
                    model = self.models.get(model_key)
                    if model:
                        preds = model.predict(days)
                        if i < len(preds):
                            daily_total += preds[i]

                predictions.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "predicted": round(daily_total, 2),
                    "lower": round(daily_total * 0.9, 2),
                    "upper": round(daily_total * 1.1, 2)
                })

            trend = self._calculate_trend([p["predicted"] for p in predictions])

        return {
            "city": city or "全省",
            "days": days,
            "trend": trend,
            "predictions": predictions,
            "total": round(sum(p["predicted"] for p in predictions), 2),
            "average": round(np.mean([p["predicted"] for p in predictions]), 2) if predictions else 0,
            "generated_at": datetime.now().isoformat()
        }

    async def get_trends(
        self,
        city: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取趋势分析"""
        trends = {}

        cities_to_analyze = [city] if city else self.CITIES

        for c in cities_to_analyze:
            if c not in self.CITIES:
                continue

            # 获取最近30天数据
            traffic_data = self.time_series.get_latest(f"{c}_traffic", 30)
            revenue_data = self.time_series.get_latest(f"{c}_revenue", 30)

            if len(traffic_data) >= 7:
                # 计算趋势
                traffic_trend = self._calculate_trend(traffic_data)
                revenue_trend = self._calculate_trend(revenue_data) if revenue_data else "unknown"

                # 计算增长率
                if len(traffic_data) >= 2:
                    growth_rate = ((traffic_data[-1] - traffic_data[0]) / traffic_data[0]) * 100
                else:
                    growth_rate = 0

                trends[c] = {
                    "traffic_trend": traffic_trend,
                    "revenue_trend": revenue_trend,
                    "growth_rate": round(growth_rate, 2),
                    "avg_traffic": round(np.mean(traffic_data), 0) if traffic_data else 0,
                    "peak_traffic": round(max(traffic_data), 0) if traffic_data else 0,
                    "current_traffic": round(traffic_data[-1], 0) if traffic_data else 0
                }

        return {
            "analysis_period": "最近30天",
            "cities": trends,
            "generated_at": datetime.now().isoformat()
        }

    async def detect_anomalies(
        self,
        city: Optional[str] = None,
        threshold: float = 2.0
    ) -> Dict[str, Any]:
        """检测异常值"""
        anomalies = []

        cities_to_check = [city] if city else self.CITIES

        for c in cities_to_check:
            if c not in self.CITIES:
                continue

            traffic_data = self.time_series.get_latest(f"{c}_traffic", 30)

            if len(traffic_data) < 10:
                continue

            # 使用Z-score检测异常
            mean = np.mean(traffic_data)
            std = np.std(traffic_data)

            for i, value in enumerate(traffic_data):
                z_score = abs((value - mean) / std) if std > 0 else 0

                if z_score > threshold:
                    timestamps = self.time_series.timestamps.get(f"{c}_traffic", [])
                    date = timestamps[-(len(traffic_data) - i)] if i < len(timestamps) else datetime.now()

                    anomalies.append({
                        "city": c,
                        "date": date.strftime("%Y-%m-%d"),
                        "value": round(value, 0),
                        "expected": round(mean, 0),
                        "deviation": round(z_score, 2),
                        "type": "high" if value > mean else "low"
                    })

        # 按偏差程度排序
        anomalies.sort(key=lambda x: x["deviation"], reverse=True)

        return {
            "anomalies": anomalies[:10],  # 返回前10个异常
            "threshold": threshold,
            "checked_cities": cities_to_check if isinstance(cities_to_check, list) else [cities_to_check],
            "generated_at": datetime.now().isoformat()
        }

    async def get_model_metrics(self) -> Dict[str, Any]:
        """获取模型性能指标"""
        metrics = {}

        for model_key, model in self.models.items():
            if not model.trained:
                continue

            # 使用最后30天数据作为验证集
            historical = self.time_series.get_latest(model_key, 30)
            if len(historical) < 10:
                continue

            # 简单计算：预测误差
            model.train(historical[:-7])  # 用前23天训练
            predictions = model.predict(7)  # 预测后7天
            actual = historical[-7:]  # 实际值

            if len(predictions) == len(actual):
                mae = np.mean([abs(p - a) for p, a in zip(predictions, actual)])
                mape = np.mean([abs((p - a) / a) for p, a in zip(predictions, actual) if a > 0]) * 100

                metrics[model_key] = {
                    "model_type": model.name,
                    "mae": round(mae, 2),
                    "mape": round(mape, 2),
                    "last_trained": datetime.now().isoformat()
                }

        return {
            "models": metrics,
            "total_models": len(self.models),
            "trained_models": sum(1 for m in self.models.values() if m.trained),
            "generated_at": datetime.now().isoformat()
        }

    # ========== 辅助方法 ==========

    def _calculate_trend(self, data: List[float]) -> str:
        """计算趋势方向"""
        if len(data) < 3:
            return "unknown"

        # 简单线性回归判断趋势
        x = np.arange(len(data))
        y = np.array(data)

        if SCIPY_SKLEARN_AVAILABLE:
            model = LinearRegression()
            model.fit(x.reshape(-1, 1), y)
            slope = model.coef_[0]
        else:
            n = len(data)
            sum_x = n * (n - 1) / 2
            sum_y = sum(y)
            sum_xy = sum(i * y[i] for i in range(n))
            sum_x2 = sum(i * i for i in range(n))

            slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)

        # 判断趋势
        mean_y = np.mean(y)
        threshold = mean_y * 0.05  # 5%阈值

        if slope > threshold:
            return "up"
        elif slope < -threshold:
            return "down"
        else:
            return "stable"

    def get_statistics(self) -> Dict[str, Any]:
        """获取服务统计信息"""
        return {
            "total_models": len(self.models),
            "trained_models": sum(1 for m in self.models.values() if m.trained),
            "cities": len(self.CITIES),
            "data_points": sum(len(v) for v in self.time_series.data.values()),
            "scipy_sklearn_available": SCIPY_SKLEARN_AVAILABLE
        }


# 全局单例
_prediction_service: Optional[PredictionService] = None


def get_prediction_service() -> PredictionService:
    """获取预测服务单例"""
    global _prediction_service
    if _prediction_service is None:
        _prediction_service = PredictionService()
    return _prediction_service
