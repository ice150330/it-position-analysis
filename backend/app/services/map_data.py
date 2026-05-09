"""
中国地图热力图数据服务 - Phase 2
提供地理坐标和热力值数据
"""

import math
from typing import Any

from app.core import DatabaseException, get_db

# 城市地理坐标数据
CITY_COORDINATES: dict[str, dict[str, float | int]] = {
    # 一线城市
    "北京": {"lng": 116.4074, "lat": 39.9042, "level": 1},
    "上海": {"lng": 121.4737, "lat": 31.2304, "level": 1},
    "广州": {"lng": 113.2644, "lat": 23.1291, "level": 1},
    "深圳": {"lng": 114.0579, "lat": 22.5431, "level": 1},
    # 新一线/二线
    "杭州": {"lng": 120.1551, "lat": 30.2741, "level": 2},
    "南京": {"lng": 118.7969, "lat": 32.0603, "level": 2},
    "苏州": {"lng": 120.5853, "lat": 31.2989, "level": 2},
    "成都": {"lng": 104.0668, "lat": 30.5728, "level": 2},
    "武汉": {"lng": 114.3054, "lat": 30.5931, "level": 2},
    "西安": {"lng": 108.9398, "lat": 34.3416, "level": 2},
    "重庆": {"lng": 106.5516, "lat": 29.5630, "level": 2},
    "天津": {"lng": 117.2008, "lat": 39.0842, "level": 2},
    "郑州": {"lng": 113.6253, "lat": 34.7466, "level": 2},
    "长沙": {"lng": 112.9388, "lat": 28.2282, "level": 2},
    "沈阳": {"lng": 123.4315, "lat": 41.8057, "level": 2},
    "青岛": {"lng": 120.3826, "lat": 36.0671, "level": 2},
    "宁波": {"lng": 121.5500, "lat": 29.8750, "level": 2},
    "东莞": {"lng": 113.7518, "lat": 23.0207, "level": 2},
    # 其他城市
    "无锡": {"lng": 120.3119, "lat": 31.4912, "level": 3},
    "佛山": {"lng": 113.1214, "lat": 23.0215, "level": 3},
    "合肥": {"lng": 117.2272, "lat": 31.8206, "level": 3},
    "大连": {"lng": 121.6147, "lat": 38.9140, "level": 3},
    "厦门": {"lng": 118.0894, "lat": 24.4798, "level": 3},
    "济南": {"lng": 117.1205, "lat": 36.6510, "level": 3},
    "哈尔滨": {"lng": 126.5340, "lat": 45.8038, "level": 3},
    "长春": {"lng": 125.3235, "lat": 43.8171, "level": 3},
    "昆明": {"lng": 102.8329, "lat": 24.8801, "level": 3},
    "石家庄": {"lng": 114.5149, "lat": 38.0423, "level": 3},
    "太原": {"lng": 112.5489, "lat": 37.8706, "level": 3},
    "南昌": {"lng": 115.8579, "lat": 28.6820, "level": 3},
    "福州": {"lng": 119.2965, "lat": 26.0745, "level": 3},
}


class MapDataService:
    """地图数据服务"""

    @staticmethod
    def get_heatmap_data(metric: str = "avg_salary") -> dict[str, Any]:
        """
        获取城市热力图数据

        Args:
            metric: 统计指标 (avg_salary/job_count/growth_rate)
                - avg_salary: 真实数据，来自数据库聚合
                - job_count: 真实数据，来自数据库聚合
                - growth_rate: **模拟数据**（hash(city)%30+10），返回 is_mock=true。
                  真实增长率需要时序数据，当前数据集为单时间点快照，无法计算

        Returns:
            {
                "metric": "avg_salary",
                "is_mock": false,
                "data": [
                    {
                        "name": "北京",
                        "value": 25000,
                        "lng": 116.4074,
                        "lat": 39.9042,
                        "level": 1,
                        "job_count": 5705,
                        "avg_salary": 25000
                    },
                    ...
                ]
            }
        """
        try:
            db = get_db()
            rows = db.execute(
                """
                SELECT
                    area as city,
                    COUNT(*) as job_count,
                    ROUND(AVG(salary_avg), 0) as avg_salary,
                    ROUND(AVG(salary_max - salary_min), 0) as salary_range
                FROM jobs
                WHERE area IN ({})
                GROUP BY area
                """.format(','.join(['?' for _ in CITY_COORDINATES])),
                list(CITY_COORDINATES.keys())
            )
        except Exception as e:
            raise DatabaseException("查询地图热力图数据失败", details={"metric": metric, "error": str(e)})

        # growth_rate 为模拟数据，需要在响应中明确标注
        is_mock = (metric == "growth_rate")

        # 构建热力图数据
        heatmap_data = []
        for row in rows:
            city = row['city']
            if city in CITY_COORDINATES:
                coord = CITY_COORDINATES[city]

                # 根据metric选择数值
                if metric == "avg_salary":
                    value = row['avg_salary'] or 0
                elif metric == "job_count":
                    value = row['job_count'] or 0
                elif metric == "growth_rate":
                    # ⚠️ 模拟数据：项目无时序快照，使用确定性 hash 占位
                    value = hash(city) % 30 + 10  # 10-40%范围
                else:
                    value = row['avg_salary'] or 0

                heatmap_data.append({
                    "name": city,
                    "value": int(value),
                    "lng": coord["lng"],
                    "lat": coord["lat"],
                    "level": coord["level"],
                    "job_count": row['job_count'],
                    "avg_salary": row['avg_salary'],
                    "salary_range": row['salary_range']
                })

        # 按数值排序
        heatmap_data.sort(key=lambda x: x["value"], reverse=True)

        return {
            "metric": metric,
            "is_mock": is_mock,
            "data": heatmap_data,
            "total_cities": len(heatmap_data)
        }

    @staticmethod
    def get_city_detail(city_name: str) -> dict[str, Any]:
        """获取城市详细信息"""
        try:
            db = get_db()

            # 基础统计
            stats = db.execute_one(
                """
                SELECT
                    COUNT(*) as job_count,
                    ROUND(AVG(salary_avg), 0) as avg_salary,
                    MIN(salary_avg) as min_salary,
                    MAX(salary_avg) as max_salary
                FROM jobs
                WHERE area = ?
                """,
                (city_name,)
            )

            # 热门职位
            top_jobs_rows = db.execute(
                """
                SELECT job_name, salary_avg, company_name
                FROM jobs
                WHERE area = ?
                ORDER BY salary_avg DESC
                LIMIT 5
                """,
                (city_name,)
            )
            top_jobs = [dict(row) for row in top_jobs_rows]

            # 经验分布
            exp_distribution_rows = db.execute(
                """
                SELECT job_exp_clean, COUNT(*) as count, ROUND(AVG(salary_avg), 0) as avg
                FROM jobs
                WHERE area = ?
                GROUP BY job_exp_clean
                ORDER BY count DESC
                """,
                (city_name,)
            )
            exp_distribution = [dict(row) for row in exp_distribution_rows]
        except Exception as e:
            raise DatabaseException("查询城市详情失败", details={"city": city_name, "error": str(e)})

        coord = CITY_COORDINATES.get(city_name, {})

        return {
            "city": city_name,
            "coordinates": coord,
            "statistics": dict(stats) if stats else {},
            "top_jobs": top_jobs,
            "exp_distribution": exp_distribution
        }

    @staticmethod
    def get_nearby_cities(city_name: str, radius: float = 200.0) -> list[dict[str, Any]]:
        """
        获取附近城市（基于距离计算）

        Args:
            city_name: 中心城市
            radius: 半径(km)
        """
        if city_name not in CITY_COORDINATES:
            return []

        center = CITY_COORDINATES[city_name]
        center_lng, center_lat = center["lng"], center["lat"]

        nearby = []
        for name, coord in CITY_COORDINATES.items():
            if name == city_name:
                continue

            # 简化距离计算（不考虑地球曲率）
            dx = (coord["lng"] - center_lng) * 111 * math.cos(math.radians(center_lat))
            dy = (coord["lat"] - center_lat) * 111
            distance = math.sqrt(dx**2 + dy**2)

            if distance <= radius:
                nearby.append({
                    "name": name,
                    "distance": round(distance, 1),
                    "coordinates": coord
                })

        nearby.sort(key=lambda x: x["distance"])
        return nearby


# 服务实例
_map_service: MapDataService | None = None


def get_map_service() -> MapDataService:
    """获取地图数据服务实例"""
    global _map_service
    if _map_service is None:
        _map_service = MapDataService()
    return _map_service
