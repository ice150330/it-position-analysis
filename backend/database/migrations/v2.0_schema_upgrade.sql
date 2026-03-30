-- 项目2.0 数据库Schema升级脚本
-- 执行时间: 2026-03-30

-- ============================================
-- 1. 扩展jobs表 - 新增字段
-- ============================================

-- 公司规模 (0-49人/50-150人/150-500人/500-1000人/1000人以上)
ALTER TABLE jobs ADD COLUMN company_size TEXT DEFAULT '未知';

-- 融资阶段 (未融资/天使轮/A轮/B轮/C轮/D轮及以上/上市公司/不需要融资)
ALTER TABLE jobs ADD COLUMN company_stage TEXT DEFAULT '未知';

-- 是否支持远程工作 (0=否, 1=是)
ALTER TABLE jobs ADD COLUMN remote_work INTEGER DEFAULT 0;

-- AI打标标签 (JSON格式存储多个标签)
ALTER TABLE jobs ADD COLUMN ai_tags TEXT DEFAULT '[]';

-- 职位类型 (全职/兼职/实习/外包)
ALTER TABLE jobs ADD COLUMN job_type TEXT DEFAULT '全职';

-- 学历要求等级 (1=大专, 2=本科, 3=硕士, 4=博士, 5=不限)
ALTER TABLE jobs ADD COLUMN edu_level INTEGER DEFAULT 2;

-- ============================================
-- 2. 新增companies表 - 公司信息
-- ============================================

CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    size TEXT DEFAULT '未知',
    stage TEXT DEFAULT '未知',
    industry TEXT DEFAULT '互联网',
    avg_salary REAL DEFAULT 0,
    job_count INTEGER DEFAULT 0,
    rating REAL DEFAULT 0,           -- 公司评分 0-5
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- 3. 新增skills表 - 技能字典
-- ============================================

CREATE TABLE IF NOT EXISTS skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    category TEXT NOT NULL,          -- 语言/框架/工具/数据库/运维/AI/其他
    popularity INTEGER DEFAULT 0,    -- 热度排名
    avg_salary REAL DEFAULT 0,       -- 平均薪资
    growth_rate REAL DEFAULT 0,      -- 增长率
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- 4. 新增job_skills表 - 职位技能关联
-- ============================================

CREATE TABLE IF NOT EXISTS job_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    is_required INTEGER DEFAULT 1,   -- 1=必需, 0=加分
    proficiency_level INTEGER DEFAULT 3, -- 1-5熟练度
    FOREIGN KEY (job_id) REFERENCES jobs(id),
    FOREIGN KEY (skill_id) REFERENCES skills(id),
    UNIQUE(job_id, skill_id)
);

-- ============================================
-- 5. 新增salary_predictions表 - 薪资预测记录
-- ============================================

CREATE TABLE IF NOT EXISTS salary_predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    experience INTEGER NOT NULL,
    education INTEGER NOT NULL,
    city TEXT NOT NULL,
    tech_stack TEXT,                 -- JSON格式技能列表
    company_size TEXT,
    remote_work INTEGER,
    
    -- 预测结果
    predicted_min INTEGER,
    predicted_max INTEGER,
    predicted_avg INTEGER,
    confidence REAL,                 -- 置信度 0-1
    
    -- 使用的模型版本
    model_version TEXT DEFAULT 'v2.0',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- 6. 新增tech_trends表 - 技术趋势时序数据
-- ============================================

CREATE TABLE IF NOT EXISTS tech_trends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_name TEXT NOT NULL,
    date TEXT NOT NULL,              -- YYYY-MM格式
    job_count INTEGER DEFAULT 0,     -- 职位数量
    avg_salary REAL DEFAULT 0,       -- 平均薪资
    growth_rate REAL DEFAULT 0,      -- 环比增长率
    UNIQUE(skill_name, date)
);

-- ============================================
-- 7. 新增skill_relations表 - 技能关联网络
-- ============================================

CREATE TABLE IF NOT EXISTS skill_relations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_a TEXT NOT NULL,
    skill_b TEXT NOT NULL,
    cooccurrence_count INTEGER DEFAULT 0, -- 共现次数
    correlation_score REAL DEFAULT 0,     -- 关联度 0-1
    UNIQUE(skill_a, skill_b)
);

-- ============================================
-- 8. 创建索引优化查询
-- ============================================

CREATE INDEX IF NOT EXISTS idx_jobs_company ON jobs(company_name);
CREATE INDEX IF NOT EXISTS idx_jobs_city ON jobs(area);
CREATE INDEX IF NOT EXISTS idx_jobs_salary ON jobs(salary_avg);
CREATE INDEX IF NOT EXISTS idx_jobs_exp ON jobs(job_exp_clean);
CREATE INDEX IF NOT EXISTS idx_jobs_edu ON jobs(edu_level);

CREATE INDEX IF NOT EXISTS idx_job_skills_job ON job_skills(job_id);
CREATE INDEX IF NOT EXISTS idx_job_skills_skill ON job_skills(skill_id);

CREATE INDEX IF NOT EXISTS idx_trends_skill_date ON tech_trends(skill_name, date);
CREATE INDEX IF NOT EXISTS idx_predictions_created ON salary_predictions(created_at);

-- ============================================
-- 9. 初始化技能字典数据
-- ============================================

INSERT OR IGNORE INTO skills (name, category) VALUES
-- 编程语言
('Python', '语言'), ('Java', '语言'), ('Go', '语言'), ('C++', '语言'),
('JavaScript', '语言'), ('TypeScript', '语言'), ('Rust', '语言'), ('PHP', '语言'),
-- 前端框架
('React', '前端'), ('Vue', '前端'), ('Angular', '前端'), ('Next.js', '前端'),
-- 后端框架
('Spring Boot', '后端'), ('Django', '后端'), ('Flask', '后端'), ('Express', '后端'),
-- 数据库
('MySQL', '数据库'), ('PostgreSQL', '数据库'), ('MongoDB', '数据库'), ('Redis', '数据库'),
('Elasticsearch', '数据库'), ('ClickHouse', '数据库'),
-- 大数据/AI
('Hadoop', '大数据'), ('Spark', '大数据'), ('Flink', '大数据'), ('Kafka', '大数据'),
('TensorFlow', 'AI'), ('PyTorch', 'AI'), ('机器学习', 'AI'), ('深度学习', 'AI'),
-- 运维/DevOps
('Docker', '运维'), ('Kubernetes', '运维'), ('Linux', '运维'), ('Jenkins', '运维'),
('Prometheus', '运维'), ('Grafana', '运维'),
-- 其他工具
('Git', '工具'), ('GitHub', '工具'), ('Jira', '工具'), ('Confluence', '工具');

-- ============================================
-- 10. 数据迁移 - 从现有数据提取公司信息
-- ============================================

INSERT OR IGNORE INTO companies (name, job_count, avg_salary)
SELECT 
    company_name,
    COUNT(*) as job_count,
    ROUND(AVG(salary_avg), 0) as avg_salary
FROM jobs
GROUP BY company_name;

-- 更新companies表的job_count
UPDATE companies SET 
    job_count = (SELECT COUNT(*) FROM jobs WHERE jobs.company_name = companies.name),
    avg_salary = (SELECT ROUND(AVG(salary_avg), 0) FROM jobs WHERE jobs.company_name = companies.name)
WHERE name IN (SELECT DISTINCT company_name FROM jobs);

-- ============================================
-- 完成
-- ============================================

SELECT '数据库Schema升级完成' as status;
SELECT 
    (SELECT COUNT(*) FROM jobs) as total_jobs,
    (SELECT COUNT(*) FROM companies) as total_companies,
    (SELECT COUNT(*) FROM skills) as total_skills;
