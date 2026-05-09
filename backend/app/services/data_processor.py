import pandas as pd
import re
import sqlite3
from pathlib import Path
from typing import Tuple, List, Optional

from app.core import get_db, DatabaseException

# 经验标准化映射
EXP_MAPPING: dict[str, str] = {
    '不限': '应届',
    '应届毕业生': '应届',
    '应届': '应届',
    '1年以内': '1-3年',
    '1年经验': '1-3年',
    '1-3年': '1-3年',
    '3-5年': '3-5年',
    '5年以上': '5-10年',
    '5-10年': '5-10年',
    '10年以上': '10年+',
}

# 技术关键词定义
TECH_KEYWORDS: dict[str, str] = {
    'python': 'language',
    'java': 'language',
    'go': 'language',
    'golang': 'language',
    'c++': 'language',
    'c': 'language',
    'javascript': 'language',
    'typescript': 'language',
    'php': 'language',
    'ruby': 'language',
    'rust': 'language',
    'scala': 'language',
    'kotlin': 'language',
    'swift': 'language',
    'r': 'language',
    'matlab': 'language',
    'vue': 'frontend',
    'react': 'frontend',
    'angular': 'frontend',
    'html': 'frontend',
    'css': 'frontend',
    'jquery': 'frontend',
    'bootstrap': 'frontend',
    'element': 'frontend',
    'antd': 'frontend',
    'spring': 'backend',
    'springboot': 'backend',
    'django': 'backend',
    'flask': 'backend',
    'fastapi': 'backend',
    'express': 'backend',
    'nestjs': 'backend',
    'laravel': 'backend',
    'mysql': 'database',
    'postgresql': 'database',
    'oracle': 'database',
    'mongodb': 'database',
    'redis': 'database',
    'elasticsearch': 'database',
    'sql': 'database',
    'hadoop': 'bigdata',
    'spark': 'bigdata',
    'flink': 'bigdata',
    'kafka': 'bigdata',
    'hive': 'bigdata',
    'hbase': 'bigdata',
    'etl': 'bigdata',
    'datawarehouse': 'bigdata',
    '算法': 'ai',
    '机器学习': 'ai',
    '深度学习': 'ai',
    'tensorflow': 'ai',
    'pytorch': 'ai',
    'nlp': 'ai',
    'cv': 'ai',
    '推荐': 'ai',
    '测试': 'devops',
    '自动化测试': 'devops',
    '运维': 'devops',
    'devops': 'devops',
    'docker': 'devops',
    'kubernetes': 'devops',
    'linux': 'devops',
    'android': 'mobile',
    'ios': 'mobile',
    '移动端': 'mobile',
    '小程序': 'mobile',
    'flutter': 'mobile',
    'react-native': 'mobile',
    '大数据': 'other',
    '云计算': 'other',
    '微服务': 'other',
    '高并发': 'other',
    '分布式': 'other',
    '区块链': 'other',
}


def parse_salary(salary_str: str | None) -> Tuple[Optional[int], Optional[int], Optional[int]]:
    """解析薪资字符串，返回(最小值, 最大值, 平均值)"""
    if not salary_str or pd.isna(salary_str):
        return None, None, None

    salary_str = str(salary_str).lower().replace('k', '000').replace(' ', '')

    # 匹配范围格式: 12k-15k 或 12000-15000
    match = re.match(r'(\d+)-(\d+)', salary_str)
    if match:
        min_sal = int(match.group(1))
        max_sal = int(match.group(2))
        # 如果数字小于100，假设是k单位
        if min_sal < 100:
            min_sal *= 1000
            max_sal *= 1000
        return min_sal, max_sal, (min_sal + max_sal) // 2

    # 匹配单一数字
    match = re.match(r'(\d+)', salary_str)
    if match:
        sal = int(match.group(1))
        if sal < 100:
            sal *= 1000
        return sal, sal, sal

    return None, None, None


def normalize_exp(exp_str: str | None) -> str:
    """标准化经验字段"""
    if not exp_str or pd.isna(exp_str):
        return '不限'

    exp_str = str(exp_str).strip()

    for key, value in EXP_MAPPING.items():
        if key in exp_str:
            return value

    return exp_str


def extract_tech_keywords(job_name: str | None) -> List[Tuple[str, str]]:
    """从技术栈关键词"""
    if not job_name:
        return []

    job_name_lower = str(job_name).lower()
    found: List[Tuple[str, str]] = []

    for keyword, category in TECH_KEYWORDS.items():
        if keyword.lower() in job_name_lower:
            found.append((keyword, category))

    return found


def clean_job_name(job_name: str | None) -> str:
    """清洗职位名称"""
    if not job_name:
        return ""
    return str(job_name).lower().strip()


def import_data(csv_path: Path) -> Tuple[int, int]:
    """导入CSV数据到数据库"""
    print(f"📊 开始导入数据: {csv_path}")

    # 读取CSV
    df = pd.read_csv(csv_path, encoding='utf-8-sig')
    print(f"📋 读取到 {len(df)} 条记录")

    # 数据清洗
    df['salary_min'], df['salary_max'], df['salary_avg'] = zip(*df['money'].apply(parse_salary))
    df['job_exp_clean'] = df['job_exp'].apply(normalize_exp)
    df['job_name_clean'] = df['job_name'].apply(clean_job_name)

    # 移除薪资解析失败的记录
    df = df.dropna(subset=['salary_avg'])
    print(f"✅ 有效数据: {len(df)} 条")

    try:
        # 写入数据库
        db = get_db()
        with db.get_db() as conn:
            cursor = conn.cursor()

            # 清空现有数据
            cursor.execute("DELETE FROM jobs")
            cursor.execute("DELETE FROM tech_keywords")

            # 插入职位数据
            for _, row in df.iterrows():
                cursor.execute('''
                    INSERT INTO jobs
                    (job_href, company_name, job_name, job_name_clean, area,
                     job_exp, job_exp_clean, job_edu, salary_min, salary_max, salary_avg, job_wel, date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    row.get('job_href', ''),
                    row.get('company_name', ''),
                    row.get('job_name', ''),
                    row.get('job_name_clean', ''),
                    row.get('area', ''),
                    row.get('job_exp', ''),
                    row.get('job_exp_clean', ''),
                    row.get('job_deu', ''),
                    row.get('salary_min', 0),
                    row.get('salary_max', 0),
                    row.get('salary_avg', 0),
                    row.get('job_wel', ''),
                    row.get('date', '')
                ))

            # 统计技术关键词
            tech_stats: dict[str, dict[str, int | str]] = {}
            for _, row in df.iterrows():
                keywords = extract_tech_keywords(row.get('job_name', ''))
                for keyword, category in keywords:
                    if keyword not in tech_stats:
                        tech_stats[keyword] = {'count': 0, 'total_salary': 0, 'category': category}
                    tech_stats[keyword]['count'] = int(tech_stats[keyword]['count']) + 1
                    tech_stats[keyword]['total_salary'] = int(tech_stats[keyword]['total_salary']) + row.get('salary_avg', 0)

            # 插入技术关键词
            for keyword, stats in tech_stats.items():
                avg_sal = int(stats['total_salary']) // int(stats['count']) if int(stats['count']) > 0 else 0
                cursor.execute('''
                    INSERT INTO tech_keywords (keyword, category, count, avg_salary)
                    VALUES (?, ?, ?, ?)
                ''', (keyword, stats['category'], stats['count'], avg_sal))

            conn.commit()
    except sqlite3.Error as e:
        raise DatabaseException("数据导入失败", details={"error": str(e), "csv_path": str(csv_path)})

    print("✅ 数据导入完成")
    print(f"   - 职位数据: {len(df)} 条")
    print(f"   - 技术关键词: {len(tech_stats)} 个")

    return len(df), len(tech_stats)
