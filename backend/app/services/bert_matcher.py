"""
BERT语义匹配服务 - Phase 3
使用Sentence Transformers进行职位语义匹配
"""

import sqlite3
import numpy as np
from typing import List, Dict, Tuple, Optional
import pickle
from pathlib import Path

# 尝试导入sentence-transformers
try:
    from sentence_transformers import SentenceTransformer, util
    BERT_AVAILABLE = True
except ImportError:
    BERT_AVAILABLE = False
    print("警告: sentence-transformers未安装，将使用TF-IDF作为备选")
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

from app.database import get_db_connection

class BERTMatcher:
    """BERT语义匹配服务"""
    
    def __init__(self):
        self.model = None
        self.job_embeddings = None
        self.jobs_data = []
        self.is_loaded = False
        
        # 模型文件路径
        self.model_dir = Path(__file__).parent.parent.parent / "models"
        self.model_dir.mkdir(exist_ok=True)
        self.embeddings_path = self.model_dir / "job_embeddings.pkl"
        self.jobs_path = self.model_dir / "jobs_index.pkl"
        
        # 备选方案
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
    
    def load_model(self):
        """加载模型"""
        if self.is_loaded:
            return
        
        if BERT_AVAILABLE:
            print("加载BERT模型...")
            # 使用轻量级中文模型
            self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        else:
            print("初始化TF-IDF向量化器...")
            self.tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        
        self._load_embeddings()
        self.is_loaded = True
    
    def _load_embeddings(self):
        """加载职位嵌入向量"""
        if self.embeddings_path.exists() and self.jobs_path.exists():
            print("加载职位嵌入向量...")
            with open(self.embeddings_path, 'rb') as f:
                self.job_embeddings = pickle.load(f)
            with open(self.jobs_path, 'rb') as f:
                self.jobs_data = pickle.load(f)
        else:
            print("未找到嵌入向量，需要重新构建...")
            self._build_index()
    
    def _build_index(self):
        """构建职位索引"""
        print("构建职位索引...")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, job_name, job_href, company_name, area, salary_avg, job_exp_clean
            FROM jobs
            WHERE salary_avg > 0
            LIMIT 5000
        """)
        
        self.jobs_data = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        print(f"索引职位数: {len(self.jobs_data)}")
        
        # 生成嵌入向量
        job_texts = [f"{job['job_name']} {job['company_name']} {job['area']}" 
                     for job in self.jobs_data]
        
        if BERT_AVAILABLE and self.model:
            print("使用BERT生成嵌入向量...")
            self.job_embeddings = self.model.encode(job_texts, show_progress_bar=True)
        else:
            print("使用TF-IDF生成向量...")
            self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(job_texts)
            self.job_embeddings = self.tfidf_matrix.toarray()
        
        # 保存
        with open(self.embeddings_path, 'wb') as f:
            pickle.dump(self.job_embeddings, f)
        with open(self.jobs_path, 'wb') as f:
            pickle.dump(self.jobs_data, f)
        
        print(f"索引已保存: {self.embeddings_path}")
    
    def find_similar_jobs(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        查找相似职位
        
        Args:
            query: 查询文本（职位描述或关键词）
            top_k: 返回结果数量
        
        Returns:
            相似职位列表，含相似度分数
        """
        self.load_model()
        
        if BERT_AVAILABLE and self.model:
            # BERT语义匹配
            query_embedding = self.model.encode([query])
            similarities = util.cos_sim(query_embedding, self.job_embeddings)[0]
            
            # 修复: 正确转换tensor为numpy数组
            if hasattr(similarities, 'numpy'):
                similarities_np = similarities.numpy()
            elif hasattr(similarities, 'cpu'):
                similarities_np = similarities.cpu().numpy()
            else:
                similarities_np = np.array(similarities)
            
            top_indices = np.argsort(similarities_np)[-top_k:][::-1]
            
            results = []
            for idx in top_indices:
                job = self.jobs_data[idx]
                similarity = float(similarities_np[idx])
                
                results.append({
                    "id": job["id"],
                    "job_name": job["job_name"],
                    "company_name": job["company_name"],
                    "area": job["area"],
                    "salary_avg": job["salary_avg"],
                    "job_exp": job["job_exp_clean"],
                    "similarity": round(similarity, 3),
                    "job_href": job["job_href"]
                })
        else:
            # TF-IDF备选
            query_vec = self.tfidf_vectorizer.transform([query])
            similarities = cosine_similarity(query_vec, self.tfidf_matrix)[0]
            top_indices = np.argsort(similarities)[-top_k:][::-1]
            
            results = []
            for idx in top_indices:
                job = self.jobs_data[idx]
                similarity = float(similarities[idx])
                
                results.append({
                    "id": job["id"],
                    "job_name": job["job_name"],
                    "company_name": job["company_name"],
                    "area": job["area"],
                    "salary_avg": job["salary_avg"],
                    "job_exp": job["job_exp_clean"],
                    "similarity": round(similarity, 3),
                    "job_href": job["job_href"]
                })
        
        return results
    
    def recommend_for_resume(self, resume_text: str, top_k: int = 10) -> Dict:
        """
        根据简历推荐职位
        
        Args:
            resume_text: 简历文本
            top_k: 返回职位数量
        
        Returns:
            推荐结果，含匹配分析
        """
        similar_jobs = self.find_similar_jobs(resume_text, top_k)
        
        # 分析推荐结果
        avg_salary = sum(j["salary_avg"] for j in similar_jobs) / len(similar_jobs) if similar_jobs else 0
        cities = list(set(j["area"] for j in similar_jobs))
        
        return {
            "recommendations": similar_jobs,
            "analysis": {
                "total_matches": len(similar_jobs),
                "avg_salary": int(avg_salary),
                "top_cities": cities[:3],
                "match_quality": "high" if similar_jobs and similar_jobs[0]["similarity"] > 0.7 else "medium"
            }
        }
    
    def match_job_description(self, job_desc: str, candidate_profiles: List[str]) -> List[Dict]:
        """
        匹配候选人到职位
        
        用于HR端：给定职位描述，匹配候选人简历
        """
        self.load_model()
        
        if BERT_AVAILABLE and self.model:
            job_embedding = self.model.encode([job_desc])
            candidate_embeddings = self.model.encode(candidate_profiles)
            similarities = util.cos_sim(job_embedding, candidate_embeddings)[0]
            
            results = []
            for i, profile in enumerate(candidate_profiles):
                results.append({
                    "profile_summary": profile[:100] + "..." if len(profile) > 100 else profile,
                    "match_score": round(float(similarities[i]), 3),
                    "rank": i + 1
                })
            
            results.sort(key=lambda x: x["match_score"], reverse=True)
            return results
        else:
            # TF-IDF备选
            all_texts = [job_desc] + candidate_profiles
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(all_texts)
            job_vec = tfidf_matrix[0]
            candidate_vecs = tfidf_matrix[1:]
            
            similarities = cosine_similarity(job_vec, candidate_vecs)[0]
            
            results = []
            for i, profile in enumerate(candidate_profiles):
                results.append({
                    "profile_summary": profile[:100] + "..." if len(profile) > 100 else profile,
                    "match_score": round(float(similarities[i]), 3),
                    "rank": i + 1
                })
            
            results.sort(key=lambda x: x["match_score"], reverse=True)
            return results

# 全局实例
_bert_matcher = None

def get_bert_matcher() -> BERTMatcher:
    """获取BERT匹配器实例"""
    global _bert_matcher
    if _bert_matcher is None:
        _bert_matcher = BERTMatcher()
    return _bert_matcher
