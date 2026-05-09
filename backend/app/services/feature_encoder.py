"""
统一特征工程模块 - 提取公共编码逻辑
"""
from typing import List, Set


class FeatureEncoder:
    """统一特征编码器"""

    # 经验年限映射
    EXP_MAP: dict[str, int] = {
        '应届生': 0,
        '1年以下': 0,
        '1-3年': 1,
        '3-5年': 2,
        '5-10年': 3,
        '10年以上': 4,
        '应届': 0,
        '10年+': 4
    }

    # 学历等级映射
    EDU_MAP: dict[str, int] = {
        '大专': 1,
        '本科': 2,
        '硕士': 3,
        '博士': 4,
        '不限': 2,
    }

    # 城市等级
    CITY_TIER: dict[int, list[str]] = {
        3: ['北京', '上海', '深圳', '广州'],
        2: ['杭州', '南京', '苏州', '成都', '武汉', '西安', '重庆', '天津'],
        1: []  # 其他城市
    }

    # 技术关键词
    TECH_KEYWORDS: list[str] = [
        'Python', 'Java', 'Go', 'C++', 'JavaScript', 'TypeScript', 'PHP', 'Rust',
        'React', 'Vue', 'Angular', 'Next.js',
        'Spring Boot', 'Django', 'Flask', 'Express',
        'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Elasticsearch',
        'Hadoop', 'Spark', 'Flink', 'Kafka',
        'TensorFlow', 'PyTorch', '机器学习', '深度学习', 'AI',
        'Docker', 'Kubernetes', 'Linux', 'Jenkins',
        '大数据', '前端', '后端', '运维', '算法'
    ]

    @classmethod
    def encode_experience(cls, exp: str) -> int:
        """编码经验年限"""
        return cls.EXP_MAP.get(exp, 2)  # 默认3-5年

    @classmethod
    def encode_education(cls, edu: str) -> int:
        """编码学历"""
        return cls.EDU_MAP.get(edu, 2)  # 默认本科

    @classmethod
    def get_city_tier(cls, city: str) -> int:
        """获取城市等级"""
        for tier, cities in cls.CITY_TIER.items():
            if any(c in city for c in cities):
                return tier
        return 1

    @classmethod
    def extract_tech_features(cls, text: str) -> List[int]:
        """提取技术栈特征 (one-hot)"""
        text_lower = text.lower()
        return [1 if kw.lower() in text_lower else 0 for kw in cls.TECH_KEYWORDS]

    @classmethod
    def extract_tech_keywords(cls, text: str) -> Set[str]:
        """从文本中提取技术关键词"""
        text_lower = text.lower()
        found: Set[str] = set()
        for kw in cls.TECH_KEYWORDS:
            if kw.lower() in text_lower:
                found.add(kw)
        return found
