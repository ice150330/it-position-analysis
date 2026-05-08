"""
深度数据分析引擎 v3
提供城市、薪资、经验、技术栈等多维度分析
"""
import numpy as np
import pandas as pd
import time
import threading
from typing import Dict, Any, List, Optional
from collections import Counter

from app.services.feature_encoder import FeatureEncoder

# Simple thread-safe cache with expiration
class CacheEntry:
    def __init__(self, data, expire_time):
        self.data = data
        self.expire_time = expire_time

    def is_expired(self):
        return time.time() > self.expire_time

class SimpleCache:
    def __init__(self, ttl_seconds: int = 300):
        self._cache: Dict[str, CacheEntry] = {}
        self._lock = threading.Lock()
        self._ttl = ttl_seconds

    def get(self, key: str) -> Optional[pd.DataFrame]:
        with self._lock:
            if key in self._cache:
                entry = self._cache[key]
                if not entry.is_expired():
                    return entry.data
                else:
                    del self._cache[key]
        return None

    def set(self, key: str, data: pd.DataFrame):
        with self._lock:
            self._cache[key] = CacheEntry(data, time.time() + self._ttl)

    def clear(self):
        with self._lock:
            self._cache = {}

# Global cache instance - 5 minutes TTL
_jobs_cache = SimpleCache(ttl_seconds=300)

class AnalyticsEngine:
    def __init__(self):
        pass

    def _get_db(self):
        from app.database import get_db_connection
        return get_db_connection()

    def _get_jobs_df(self, use_cache: bool = True) -> pd.DataFrame:
        """获取职位数据 - 使用缓存优化性能，5分钟过期"""
        cache_key = "jobs_df_all"

        # Try to get from cache
        if use_cache:
            cached_df = _jobs_cache.get(cache_key)
            if cached_df is not None:
                return cached_df

        conn = self._get_db()
        cursor = conn.execute("SELECT * FROM jobs WHERE salary_avg IS NOT NULL")
        rows = cursor.fetchall()
        df = pd.DataFrame(rows, columns=[col[0] for col in cursor.description])
        # Don't close connection - it's cached

        # Store in cache
        if use_cache:
            _jobs_cache.set(cache_key, df)

        return df

    def invalidate_cache(self):
        """手动失效缓存"""
        _jobs_cache.clear()

    def get_overview(self) -> Dict[str, Any]:
        df = self._get_jobs_df()
        return {
            "total_jobs": len(df),
            "total_companies": df['company_name'].nunique(),
            "avg_salary": round(df['salary_avg'].mean()),
            "median_salary": round(df['salary_avg'].median()),
            "salary_min": int(df['salary_avg'].min()),
            "salary_max": int(df['salary_avg'].max()),
            "top_city": df['area'].str.split('·').str[0].mode()[0] if len(df) > 0 else '',
            "city_count": df['area'].str.split('·').str[0].nunique(),
            "update_time": pd.Timestamp.now().isoformat(),
        }

    def get_city_analytics(self, limit: int = 20) -> Dict[str, Any]:
        df = self._get_jobs_df()
        df['city'] = df['area'].str.split('·').str[0]

        city_stats = df.groupby('city').agg({
            'salary_avg': ['mean', 'median', 'min', 'max', 'count'],
        }).reset_index()
        city_stats.columns = ['city', 'avg_salary', 'median_salary', 'min_salary', 'max_salary', 'job_count']
        city_stats = city_stats.sort_values('avg_salary', ascending=False).head(limit)

        # 经验分布
        exp_dist = df.groupby(['city', 'job_exp_clean']).size().unstack(fill_value=0)

        result = []
        for _, row in city_stats.iterrows():
            city = row['city']
            result.append({
                'city': city,
                'avg_salary': round(row['avg_salary']),
                'median_salary': round(row['median_salary']),
                'min_salary': int(row['min_salary']),
                'max_salary': int(row['max_salary']),
                'job_count': int(row['job_count']),
                'exp_distribution': exp_dist.loc[city].to_dict() if city in exp_dist.index else {},
            })

        return {"cities": result, "total": len(result)}

    def get_salary_analytics(self) -> Dict[str, Any]:
        df = self._get_jobs_df()
        salaries = df['salary_avg'].dropna()

        # 分布区间
        bins = [0, 8000, 12000, 18000, 25000, 35000, 50000, 100000]
        labels = ['<8k', '8-12k', '12-18k', '18-25k', '25-35k', '35-50k', '>50k']
        df['salary_range'] = pd.cut(df['salary_avg'], bins=bins, labels=labels)
        dist = df['salary_range'].value_counts().sort_index()

        # 分位数
        percentiles = [10, 25, 50, 75, 90]
        quantiles = {f'p{p}': int(salaries.quantile(p/100)) for p in percentiles}

        return {
            "distribution": [{"range": str(k), "count": int(v)} for k, v in dist.items()],
            "statistics": {
                "mean": round(salaries.mean()),
                "median": round(salaries.median()),
                "std": round(salaries.std()),
                "min": int(salaries.min()),
                "max": int(salaries.max()),
                **quantiles,
            },
            "sample_size": len(salaries),
        }

    def get_experience_analytics(self) -> Dict[str, Any]:
        df = self._get_jobs_df()
        df['exp_encoded'] = df['job_exp_clean'].apply(FeatureEncoder.encode_experience)
        df = df.sort_values('exp_encoded')

        exp_stats = df.groupby('job_exp_clean').agg({
            'salary_avg': ['mean', 'median', 'count'],
        }).reset_index()
        exp_stats.columns = ['experience', 'avg_salary', 'median_salary', 'job_count']

        result = []
        for _, row in exp_stats.iterrows():
            result.append({
                'experience': row['experience'],
                'avg_salary': round(row['avg_salary']),
                'median_salary': round(row['median_salary']),
                'job_count': int(row['job_count']),
            })

        return {"experience_levels": result}

    def get_tech_analytics(self, limit: int = 20) -> Dict[str, Any]:
        df = self._get_jobs_df()
        tech_salary = {}
        tech_count = {}

        for tech in FeatureEncoder.TECH_KEYWORDS[:30]:
            tech_jobs = df[df['job_name'].str.contains(tech, case=False, na=False)]
            if len(tech_jobs) > 5:
                tech_salary[tech] = tech_jobs['salary_avg'].mean()
                tech_count[tech] = len(tech_jobs)

        # 按热度排序
        sorted_tech = sorted(tech_count.items(), key=lambda x: x[1], reverse=True)[:limit]

        result = []
        for tech, count in sorted_tech:
            result.append({
                'tech': tech,
                'count': int(count),
                'avg_salary': round(tech_salary.get(tech, 0)),
            })

        return {"technologies": result, "total": len(result)}

    def get_correlation_matrix(self) -> Dict[str, Any]:
        df = self._get_jobs_df()
        df['exp_numeric'] = df['job_exp_clean'].apply(FeatureEncoder.encode_experience)
        df['edu_numeric'] = df['job_edu'].apply(FeatureEncoder.encode_education)
        df['city_tier'] = df['area'].apply(FeatureEncoder.get_city_tier)

        features = ['salary_avg', 'exp_numeric', 'edu_numeric', 'city_tier']
        corr = df[features].corr()

        return {
            "features": features,
            "matrix": corr.values.tolist(),
        }

    def get_filters(self) -> Dict[str, Any]:
        df = self._get_jobs_df()
        return {
            "cities": df['area'].str.split('·').str[0].dropna().unique().tolist(),
            "experience": df['job_exp_clean'].dropna().unique().tolist(),
            "education": df['job_edu'].dropna().unique().tolist(),
            "technologies": FeatureEncoder.TECH_KEYWORDS[:20],
        }


# Global instance
_analytics_engine = None

def get_analytics_engine():
    global _analytics_engine
    if _analytics_engine is None:
        _analytics_engine = AnalyticsEngine()
    return _analytics_engine
