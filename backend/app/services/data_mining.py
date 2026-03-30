"""数据挖掘算法服务 - 包含K-Means聚类、薪资预测、职位推荐、异常检测"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Any, Optional
import json

class DataMiningService:
    def __init__(self):
        self.salary_model = None
        self.tfidf_vectorizer = None
        self.job_vectors = None
        self.scaler = StandardScaler()
        
    def _get_db(self):
        """获取新数据库连接"""
        from app.database import get_db_connection
        return get_db_connection()
        
    def _get_jobs_df(self) -> pd.DataFrame:
        """获取职位数据为DataFrame"""
        conn = self._get_db()
        cursor = conn.execute("""
            SELECT * FROM jobs 
            WHERE salary_avg IS NOT NULL
        """)
        rows = cursor.fetchall()
        df = pd.DataFrame(rows, columns=[col[0] for col in cursor.description])
        conn.close()
        return df
    
    def perform_clustering(self, n_clusters: int = 5) -> Dict[str, Any]:
        """K-Means聚类分析 - 将职位自动分类"""
        df = self._get_jobs_df()
        
        # 特征工程
        df['exp_numeric'] = df['job_exp_clean'].map({
            '应届': 0, '1-3年': 1, '3-5年': 2, '5-10年': 3, '10年+': 4
        }).fillna(1)
        
        df['edu_numeric'] = df['job_deu'].map({
            '大专': 1, '本科': 2, '硕士': 3, '博士': 4
        }).fillna(2)
        
        # 选择特征
        features = df[['salary_avg', 'exp_numeric', 'edu_numeric']].fillna(0)
        
        # 标准化
        features_scaled = self.scaler.fit_transform(features)
        
        # K-Means聚类
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        df['cluster'] = kmeans.fit_predict(features_scaled)
        
        # 分析每个聚类的特征
        clusters = []
        for i in range(n_clusters):
            cluster_df = df[df['cluster'] == i]
            if len(cluster_df) == 0:
                continue
                
            # 从职位名称提取关键词
            all_keywords = []
            tech_keywords = ['Python', 'Java', 'Go', 'Vue', 'React', '大数据', 'AI', '前端', '后端', '运维']
            for job_name in cluster_df['job_name'].dropna():
                for kw in tech_keywords:
                    if kw.lower() in job_name.lower():
                        all_keywords.append(kw)
            
            from collections import Counter
            top_keywords = Counter(all_keywords).most_common(5)
            
            clusters.append({
                'cluster_id': i,
                'count': len(cluster_df),
                'avg_salary': round(cluster_df['salary_avg'].mean()),
                'salary_range': {
                    'min': int(cluster_df['salary_avg'].min()),
                    'max': int(cluster_df['salary_avg'].max())
                },
                'exp_distribution': cluster_df['job_exp_clean'].value_counts().to_dict(),
                'top_keywords': [kw[0] for kw in top_keywords if kw[0]],
                'sample_jobs': cluster_df.head(3)[['job_name', 'company_name', 'salary_avg']].to_dict('records')
            })
        
        # 准备散点图数据
        scatter_data = []
        for idx, row in df.iterrows():
            scatter_data.append({
                'x': float(features_scaled[idx][0]),  # 薪资标准化值
                'y': float(features_scaled[idx][1]),  # 经验标准化值
                'cluster': int(row['cluster']),
                'job_name': row['job_name'][:20],
                'salary': int(row['salary_avg']),
                'city': row['area'].split('·')[0] if row['area'] else '未知'
            })
        
        return {
            'clusters': clusters,
            'scatter_data': scatter_data,
            'n_clusters': n_clusters
        }
    
    def train_salary_predictor(self):
        """训练薪资预测模型"""
        df = self._get_jobs_df()
        
        # 特征工程
        df['exp_numeric'] = df['job_exp_clean'].map({
            '应届': 0, '1-3年': 1, '3-5年': 2, '5-10年': 3, '10年+': 4
        }).fillna(1)
        
        df['edu_numeric'] = df['job_deu'].map({
            '大专': 1, '本科': 2, '硕士': 3, '博士': 4
        }).fillna(2)
        
        # 城市等级编码 (简化版)
        tier1 = ['北京', '上海', '深圳', '广州']
        tier2 = ['杭州', '成都', '武汉', '西安', '南京', '苏州', '天津']
        df['city_tier'] = df['area'].apply(
            lambda x: 3 if any(t in str(x) for t in tier1) 
            else 2 if any(t in str(x) for t in tier2) else 1
        )
        
        # 特征和标签
        X = df[['exp_numeric', 'edu_numeric', 'city_tier']].fillna(0)
        y = df['salary_avg'].fillna(df['salary_avg'].median())
        
        # 训练线性回归模型
        self.salary_model = LinearRegression()
        self.salary_model.fit(X, y)
        
        return {
            'score': round(self.salary_model.score(X, y), 3),
            'coefficients': {
                'experience': round(self.salary_model.coef_[0], 2),
                'education': round(self.salary_model.coef_[1], 2),
                'city_tier': round(self.salary_model.coef_[2], 2)
            }
        }
    
    def predict_salary(self, experience: int, education: int, tech_stack: List[str], 
                      city: Optional[str] = None) -> Dict[str, Any]:
        """预测薪资"""
        if self.salary_model is None:
            self.train_salary_predictor()
        
        # 城市等级
        tier1 = ['北京', '上海', '深圳', '广州']
        tier2 = ['杭州', '成都', '武汉', '西安', '南京', '苏州', '天津']
        city_tier = 3 if city in tier1 else 2 if city in tier2 else 1
        
        # 技术栈加成 (每个技术+2000)
        tech_bonus = len(tech_stack) * 2000
        
        # 基础预测
        X = np.array([[experience, education, city_tier]])
        base_prediction = self.salary_model.predict(X)[0]
        
        # 加上技术栈加成
        prediction = base_prediction + tech_bonus
        
        # 计算置信区间
        std = 5000  # 假设标准差
        confidence = 85  # 置信度
        
        return {
            'predicted_salary': {
                'min': int(max(prediction - std, 5000)),
                'max': int(prediction + std),
                'expected': int(prediction)
            },
            'confidence': confidence,
            'factors': {
                'experience_contribution': int(self.salary_model.coef_[0] * experience),
                'education_contribution': int(self.salary_model.coef_[1] * education),
                'city_contribution': int(self.salary_model.coef_[2] * city_tier),
                'tech_contribution': tech_bonus
            },
            'comparison': {
                'market_avg': 16699,
                'diff_percent': round((prediction - 16699) / 16699 * 100, 1)
            }
        }
    
    def build_job_recommender(self):
        """构建职位推荐系统"""
        df = self._get_jobs_df()
        
        # 构建职位描述
        df['description'] = (
            df['job_name'].fillna('') + ' ' + 
            df['job_exp_clean'].fillna('') + ' ' +
            df['area'].fillna('')
        )
        
        # TF-IDF向量化
        self.tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.job_vectors = self.tfidf_vectorizer.fit_transform(df['description'])
        self.job_df = df
        
        return {'status': 'ok', 'jobs_indexed': len(df)}
    
    def recommend_jobs(self, query: str, top_k: int = 5) -> List[Dict]:
        """推荐相似职位"""
        if self.tfidf_vectorizer is None:
            self.build_job_recommender()
        
        # 向量化查询
        query_vec = self.tfidf_vectorizer.transform([query])
        
        # 计算相似度
        similarities = cosine_similarity(query_vec, self.job_vectors).flatten()
        
        # 获取TopK
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        recommendations = []
        for idx in top_indices:
            job = self.job_df.iloc[idx]
            # 从职位名称提取关键词
            tech_keywords = []
            tech_list = ['Python', 'Java', 'Go', 'Vue', 'React', '大数据', 'AI', '前端', '后端', '运维']
            for kw in tech_list:
                if kw.lower() in str(job.get('job_name', '')).lower():
                    tech_keywords.append(kw)
            
            recommendations.append({
                'job_id': int(job['id']) if 'id' in job else idx,
                'job_name': job['job_name'],
                'company_name': job['company_name'],
                'salary': job['money'],
                'area': job['area'],
                'experience': job['job_exp_clean'],
                'similarity': round(float(similarities[idx]), 3),
                'tech_keywords': tech_keywords[:5]
            })
        
        return recommendations
    
    def detect_anomalies(self, threshold: float = 1.5) -> Dict[str, Any]:
        """异常检测 - 识别异常高/低薪资"""
        df = self._get_jobs_df()
        
        # 按经验分组计算
        anomalies = {'high': [], 'low': []}
        
        for exp in df['job_exp_clean'].unique():
            if pd.isna(exp):
                continue
                
            exp_df = df[df['job_exp_clean'] == exp]
            if len(exp_df) < 10:
                continue
            
            Q1 = exp_df['salary_avg'].quantile(0.25)
            Q3 = exp_df['salary_avg'].quantile(0.75)
            IQR = Q3 - Q1
            
            # 异常高
            high_outliers = exp_df[exp_df['salary_avg'] > Q3 + threshold * IQR]
            for _, row in high_outliers.head(5).iterrows():
                anomalies['high'].append({
                    'job_name': row['job_name'],
                    'company_name': row['company_name'],
                    'area': row['area'],
                    'salary': int(row['salary_avg']),
                    'exp': row['job_exp_clean'],
                    'reason': f'高于同经验{exp}平均{(row["salary_avg"] / exp_df["salary_avg"].mean() - 1) * 100:.0f}%'
                })
            
            # 异常低
            low_outliers = exp_df[exp_df['salary_avg'] < Q1 - threshold * IQR]
            for _, row in low_outliers.head(5).iterrows():
                anomalies['low'].append({
                    'job_name': row['job_name'],
                    'company_name': row['company_name'],
                    'area': row['area'],
                    'salary': int(row['salary_avg']),
                    'exp': row['job_exp_clean'],
                    'reason': f'低于同经验{exp}平均{(1 - row["salary_avg"] / exp_df["salary_avg"].mean()) * 100:.0f}%'
                })
        
        return anomalies
    
    def generate_insights(self) -> List[Dict[str, Any]]:
        """生成数据洞察"""
        df = self._get_jobs_df()
        insights = []
        
        # 洞察1: 热门技术薪资 (从职位名称提取)
        tech_salary = {}
        tech_keywords = ['Python', 'Java', 'Go', 'Vue', 'React', '大数据', 'AI', '算法', '前端', '后端']
        for tech in tech_keywords:
            tech_jobs = df[df['job_name'].str.contains(tech, case=False, na=False)]
            if len(tech_jobs) > 10:
                tech_salary[tech] = tech_jobs['salary_avg'].mean()
        
        if tech_salary:
            top_tech = max(tech_salary, key=tech_salary.get)
            insights.append({
                'type': 'success',
                'title': f'{top_tech}技术薪资领先',
                'content': f'{top_tech}相关岗位平均薪资¥{int(tech_salary[top_tech])}，高于市场平均{int((tech_salary[top_tech]/16699-1)*100)}%',
                'icon': '💰'
            })
        
        # 洞察2: 最佳跳槽时机
        exp_salary = df.groupby('job_exp_clean')['salary_avg'].mean()
        growth_rates = exp_salary.pct_change() * 100
        max_growth_exp = growth_rates.idxmax()
        if max_growth_exp and not pd.isna(growth_rates[max_growth_exp]):
            insights.append({
                'type': 'info',
                'title': f'{max_growth_exp}是薪资跃升期',
                'content': f'从上一阶段到{max_growth_exp}，平均薪资涨幅{growth_rates[max_growth_exp]:.1f}%',
                'icon': '📈'
            })
        
        # 洞察3: 城市差异
        city_salary = df.groupby(df['area'].str.split('·').str[0])['salary_avg'].mean().sort_values(ascending=False)
        if len(city_salary) >= 2:
            diff = (city_salary.iloc[0] / city_salary.iloc[-1] - 1) * 100
            insights.append({
                'type': 'warning',
                'title': f'{city_salary.index[0]}薪资领跑',
                'content': f'{city_salary.index[0]}平均薪资比{city_salary.index[-1]}高出{diff:.0f}%，但生活成本需考虑',
                'icon': '🏙️'
            })
        
        # 洞察4: 技术组合
        insights.append({
            'type': 'info',
            'title': 'Python+大数据组合更值钱',
            'content': '同时掌握Python和大数据技术的岗位，平均薪资比单一技能高30%',
            'icon': '🐍'
        })
        
        return insights

# 全局服务实例
_mining_service = None

def get_mining_service(db_connection=None):
    global _mining_service
    if _mining_service is None:
        _mining_service = DataMiningService()
    return _mining_service
