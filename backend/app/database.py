import sqlite3
import os
from pathlib import Path

DATABASE_DIR = Path(__file__).parent.parent / "database"
DATABASE_PATH = DATABASE_DIR / "jobs.db"
DATA_DIR = Path(__file__).parent.parent / "data"

def get_db_connection():
    """获取数据库连接"""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """初始化数据库表结构"""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 职位主表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_href TEXT,
            company_name TEXT,
            job_name TEXT,
            job_name_clean TEXT,
            area TEXT,
            job_exp TEXT,
            job_exp_clean TEXT,
            job_edu TEXT,
            salary_min INTEGER,
            salary_max INTEGER,
            salary_avg INTEGER,
            job_wel TEXT,
            date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 技术关键词表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tech_keywords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT UNIQUE,
            category TEXT,
            count INTEGER DEFAULT 0,
            avg_salary INTEGER
        )
    ''')
    
    # 创建索引
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_area ON jobs(area)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_job_exp_clean ON jobs(job_exp_clean)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_salary_avg ON jobs(salary_avg)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_keyword ON tech_keywords(keyword)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_count ON tech_keywords(count DESC)')
    
    conn.commit()
    conn.close()
    print("✅ 数据库初始化完成")
