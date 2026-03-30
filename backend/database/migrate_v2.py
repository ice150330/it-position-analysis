#!/usr/bin/env python3
"""
数据库Schema升级脚本 v2.0
使用Python执行SQL，避免依赖sqlite3 CLI
"""

import sqlite3
import sys
from pathlib import Path

# 数据库路径
DB_PATH = Path(__file__).parent / "jobs.db"

def migrate():
    """执行数据库迁移"""
    print(f"连接数据库: {DB_PATH}")
    
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    try:
        # 1. 扩展jobs表
        print("1. 扩展jobs表...")
        new_columns = [
            ("company_size", "TEXT DEFAULT '未知'"),
            ("company_stage", "TEXT DEFAULT '未知'"),
            ("remote_work", "INTEGER DEFAULT 0"),
            ("ai_tags", "TEXT DEFAULT '[]'"),
            ("job_type", "TEXT DEFAULT '全职'"),
            ("edu_level", "INTEGER DEFAULT 2"),
        ]
        
        for col_name, col_type in new_columns:
            try:
                cursor.execute(f"ALTER TABLE jobs ADD COLUMN {col_name} {col_type}")
                print(f"  ✓ 添加列: {col_name}")
            except sqlite3.OperationalError as e:
                if "duplicate column" in str(e).lower():
                    print(f"  ℹ 列已存在: {col_name}")
                else:
                    raise
        
        # 2. 创建companies表
        print("2. 创建companies表...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                size TEXT DEFAULT '未知',
                stage TEXT DEFAULT '未知',
                industry TEXT DEFAULT '互联网',
                avg_salary REAL DEFAULT 0,
                job_count INTEGER DEFAULT 0,
                rating REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("  ✓ companies表已创建")
        
        # 3. 创建skills表
        print("3. 创建skills表...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                category TEXT NOT NULL,
                popularity INTEGER DEFAULT 0,
                avg_salary REAL DEFAULT 0,
                growth_rate REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("  ✓ skills表已创建")
        
        # 4. 创建job_skills表
        print("4. 创建job_skills表...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id INTEGER NOT NULL,
                skill_id INTEGER NOT NULL,
                is_required INTEGER DEFAULT 1,
                proficiency_level INTEGER DEFAULT 3,
                FOREIGN KEY (job_id) REFERENCES jobs(id),
                FOREIGN KEY (skill_id) REFERENCES skills(id),
                UNIQUE(job_id, skill_id)
            )
        ''')
        print("  ✓ job_skills表已创建")
        
        # 5. 创建salary_predictions表
        print("5. 创建salary_predictions表...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS salary_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                experience INTEGER NOT NULL,
                education INTEGER NOT NULL,
                city TEXT NOT NULL,
                tech_stack TEXT,
                company_size TEXT,
                remote_work INTEGER,
                predicted_min INTEGER,
                predicted_max INTEGER,
                predicted_avg INTEGER,
                confidence REAL,
                model_version TEXT DEFAULT 'v2.0',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("  ✓ salary_predictions表已创建")
        
        # 6. 创建tech_trends表
        print("6. 创建tech_trends表...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tech_trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                skill_name TEXT NOT NULL,
                date TEXT NOT NULL,
                job_count INTEGER DEFAULT 0,
                avg_salary REAL DEFAULT 0,
                growth_rate REAL DEFAULT 0,
                UNIQUE(skill_name, date)
            )
        ''')
        print("  ✓ tech_trends表已创建")
        
        # 7. 创建skill_relations表
        print("7. 创建skill_relations表...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS skill_relations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                skill_a TEXT NOT NULL,
                skill_b TEXT NOT NULL,
                cooccurrence_count INTEGER DEFAULT 0,
                correlation_score REAL DEFAULT 0,
                UNIQUE(skill_a, skill_b)
            )
        ''')
        print("  ✓ skill_relations表已创建")
        
        # 8. 创建索引
        print("8. 创建索引...")
        indexes = [
            ("idx_jobs_company", "jobs(company_name)"),
            ("idx_jobs_city", "jobs(area)"),
            ("idx_jobs_salary", "jobs(salary_avg)"),
            ("idx_jobs_exp", "jobs(job_exp_clean)"),
            ("idx_jobs_edu", "jobs(edu_level)"),
        ]
        for idx_name, idx_def in indexes:
            try:
                cursor.execute(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {idx_def}")
                print(f"  ✓ 索引: {idx_name}")
            except Exception as e:
                print(f"  ✗ 索引失败 {idx_name}: {e}")
        
        # 9. 初始化技能数据
        print("9. 初始化技能字典...")
        skills_data = [
            # 编程语言
            ('Python', '语言'), ('Java', '语言'), ('Go', '语言'), ('C++', '语言'),
            ('JavaScript', '语言'), ('TypeScript', '语言'), ('Rust', '语言'), ('PHP', '语言'),
            # 前端框架
            ('React', '前端'), ('Vue', '前端'), ('Angular', '前端'), ('Next.js', '前端'),
            # 后端框架
            ('Spring Boot', '后端'), ('Django', '后端'), ('Flask', '后端'), ('Express', '后端'),
            # 数据库
            ('MySQL', '数据库'), ('PostgreSQL', '数据库'), ('MongoDB', '数据库'), ('Redis', '数据库'),
            ('Elasticsearch', '数据库'), ('ClickHouse', '数据库'),
            # 大数据/AI
            ('Hadoop', '大数据'), ('Spark', '大数据'), ('Flink', '大数据'), ('Kafka', '大数据'),
            ('TensorFlow', 'AI'), ('PyTorch', 'AI'), ('机器学习', 'AI'), ('深度学习', 'AI'),
            # 运维/DevOps
            ('Docker', '运维'), ('Kubernetes', '运维'), ('Linux', '运维'), ('Jenkins', '运维'),
            # 其他
            ('Git', '工具'), ('GitHub', '工具'),
        ]
        
        for name, category in skills_data:
            try:
                cursor.execute(
                    "INSERT OR IGNORE INTO skills (name, category) VALUES (?, ?)",
                    (name, category)
                )
            except Exception as e:
                print(f"  ✗ 技能插入失败 {name}: {e}")
        print(f"  ✓ 已插入{len(skills_data)}个技能")
        
        # 10. 迁移公司信息
        print("10. 迁移公司信息...")
        cursor.execute('''
            INSERT OR IGNORE INTO companies (name, job_count, avg_salary)
            SELECT company_name, COUNT(*), ROUND(AVG(salary_avg), 0)
            FROM jobs
            GROUP BY company_name
        ''')
        print(f"  ✓ 已迁移{cursor.rowcount}家公司")
        
        conn.commit()
        print("\n✅ 数据库Schema升级完成!")
        
        # 统计信息
        cursor.execute("SELECT COUNT(*) FROM jobs")
        jobs_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM companies")
        companies_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM skills")
        skills_count = cursor.fetchone()[0]
        
        print(f"\n📊 数据统计:")
        print(f"  - 职位总数: {jobs_count}")
        print(f"  - 公司总数: {companies_count}")
        print(f"  - 技能总数: {skills_count}")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ 升级失败: {e}")
        sys.exit(1)
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
