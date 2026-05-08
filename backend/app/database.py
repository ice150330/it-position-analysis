import sqlite3
import os
import threading
from pathlib import Path
from contextlib import contextmanager

DATABASE_DIR = Path(__file__).parent.parent / "database"
DATABASE_PATH = DATABASE_DIR / "jobs.db"
DATA_DIR = Path(__file__).parent.parent / "data"

# Connection cache for performance optimization
_connection_cache = {}
_cache_lock = threading.Lock()

def get_db_connection():
    """获取数据库连接 - 使用连接缓存提高性能"""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    # Use thread-based connection pooling
    thread_id = threading.get_ident()

    with _cache_lock:
        if thread_id in _connection_cache:
            conn = _connection_cache[thread_id]
            # Verify connection is still valid
            try:
                conn.execute("SELECT 1")
                return conn
            except:
                # Connection is stale, remove from cache
                del _connection_cache[thread_id]

        # Create new connection
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        _connection_cache[thread_id] = conn
        return conn

@contextmanager
def get_db_connection_context():
    """上下文管理器方式的数据库连接 - 用于需要确保连接关闭的场景"""
    conn = get_db_connection()
    try:
        yield conn
    finally:
        pass  # Connection is cached, don't close

def close_all_connections():
    """关闭所有缓存的连接 - 用于应用关闭时"""
    global _connection_cache
    with _cache_lock:
        for conn in _connection_cache.values():
            try:
                conn.close()
            except:
                pass
        _connection_cache = {}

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

    # 技能表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            category TEXT,
            popularity INTEGER DEFAULT 0,
            avg_salary INTEGER,
            growth_rate REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 公司表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            size TEXT,
            stage TEXT,
            industry TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 技术趋势表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tech_trends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_name TEXT NOT NULL,
            date TEXT NOT NULL,
            job_count INTEGER DEFAULT 0,
            avg_salary INTEGER,
            growth_rate REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(skill_name, date)
        )
    ''')

    # 技能关联关系表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS skill_relations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill1_id INTEGER NOT NULL,
            skill2_id INTEGER NOT NULL,
            correlation REAL DEFAULT 0.0,
            cooccurrence INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (skill1_id) REFERENCES skills(id),
            FOREIGN KEY (skill2_id) REFERENCES skills(id),
            UNIQUE(skill1_id, skill2_id)
        )
    ''')

    # 创建索引
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_area ON jobs(area)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_job_exp_clean ON jobs(job_exp_clean)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_salary_avg ON jobs(salary_avg)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_keyword ON tech_keywords(keyword)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_count ON tech_keywords(count DESC)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_skill_name ON skills(name)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_tech_trends_skill ON tech_trends(skill_name)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_tech_trends_date ON tech_trends(date)')
    # 额外的性能优化索引
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_company_name ON jobs(company_name)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_job_name ON jobs(job_name)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_job_edu ON jobs(job_edu)')

    conn.commit()
    conn.close()
    print("✅ 数据库初始化完成")
