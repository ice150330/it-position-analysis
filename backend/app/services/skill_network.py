"""
技能关联网络服务 - Phase 2
构建技能共现网络，推荐相关技能
"""

import sqlite3
import networkx as nx
from typing import List, Dict, Tuple, Set
from collections import defaultdict, Counter
from app.database import get_db_connection

class SkillNetworkService:
    """技能网络服务"""
    
    # 预定义技能关键词
    SKILL_KEYWORDS = {
        # 编程语言
        'Python': ['python', 'py'],
        'Java': ['java'],
        'Go': ['go', 'golang'],
        'C++': ['c++', 'cpp'],
        'JavaScript': ['javascript', 'js'],
        'TypeScript': ['typescript', 'ts'],
        'PHP': ['php'],
        'Rust': ['rust'],
        
        # 前端框架
        'React': ['react'],
        'Vue': ['vue', 'vue.js'],
        'Angular': ['angular'],
        'Next.js': ['next.js', 'nextjs'],
        
        # 后端框架
        'Spring Boot': ['spring', 'springboot'],
        'Django': ['django'],
        'Flask': ['flask'],
        'Express': ['express'],
        
        # 数据库
        'MySQL': ['mysql'],
        'PostgreSQL': ['postgresql', 'postgres'],
        'MongoDB': ['mongodb', 'mongo'],
        'Redis': ['redis'],
        'Elasticsearch': ['elasticsearch', 'es'],
        
        # 大数据/AI
        'Hadoop': ['hadoop'],
        'Spark': ['spark'],
        'Flink': ['flink'],
        'Kafka': ['kafka'],
        'TensorFlow': ['tensorflow', 'tf'],
        'PyTorch': ['pytorch'],
        '机器学习': ['机器学习'],
        '深度学习': ['深度学习', 'deep learning'],
        'AI': ['ai', '人工智能'],
        
        # 运维/DevOps
        'Docker': ['docker'],
        'Kubernetes': ['kubernetes', 'k8s'],
        'Linux': ['linux'],
        'Jenkins': ['jenkins'],
        
        # 其他
        'Git': ['git'],
        '大数据': ['大数据', 'big data'],
        '前端': ['前端', 'frontend'],
        '后端': ['后端', '后台', 'backend'],
        '运维': ['运维', 'devops'],
    }
    
    def __init__(self):
        self.graph = nx.Graph()
        self.skill_cooccurrence = defaultdict(lambda: defaultdict(int))
        self._build_network()
    
    def _extract_skills_from_text(self, text: str) -> Set[str]:
        """从文本中提取技能关键词"""
        text_lower = text.lower()
        found_skills = set()
        
        for skill, keywords in self.SKILL_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_skills.add(skill)
                    break
        
        return found_skills
    
    def _build_network(self):
        """构建技能关联网络"""
        print("构建技能关联网络...")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT job_name FROM jobs WHERE job_name IS NOT NULL")
        jobs = cursor.fetchall()
        conn.close()
        
        # 统计技能共现
        for job in jobs:
            job_name = job['job_name']
            skills = self._extract_skills_from_text(job_name)
            
            # 更新共现矩阵
            for skill1 in skills:
                for skill2 in skills:
                    if skill1 != skill2:
                        self.skill_cooccurrence[skill1][skill2] += 1
        
        # 构建NetworkX图
        for skill1, connections in self.skill_cooccurrence.items():
            for skill2, count in connections.items():
                if count >= 5:  # 最少共现次数
                    self.graph.add_edge(skill1, skill2, weight=count)
        
        print(f"技能网络构建完成: {self.graph.number_of_nodes()} 个节点, {self.graph.number_of_edges()} 条边")
    
    def get_related_skills(self, skill: str, limit: int = 5) -> List[Dict]:
        """获取相关技能"""
        if skill not in self.skill_cooccurrence:
            return []
        
        # 获取共现次数最高的相关技能
        related = []
        for other_skill, count in self.skill_cooccurrence[skill].items():
            if count >= 5:
                related.append({
                    "skill": other_skill,
                    "cooccurrence": count,
                    "score": count  # 可以添加更多权重计算
                })
        
        # 排序并限制数量
        related.sort(key=lambda x: x["cooccurrence"], reverse=True)
        return related[:limit]
    
    def get_skill_network(self, center_skill: str, depth: int = 1) -> Dict:
        """
        获取技能网络数据（用于可视化）
        
        Args:
            center_skill: 中心技能
            depth: 网络深度 (1-2)
        
        Returns:
            {
                "nodes": [{"id": "Python", "name": "Python", "category": "语言"}, ...],
                "edges": [{"source": "Python", "target": "Django", "weight": 100}, ...]
            }
        """
        if center_skill not in self.graph:
            return {"nodes": [], "edges": []}
        
        nodes = set([center_skill])
        edges = []
        
        # 获取指定深度的邻居
        if depth == 1:
            neighbors = list(self.graph.neighbors(center_skill))
            nodes.update(neighbors)
            
            for neighbor in neighbors:
                weight = self.graph[center_skill][neighbor].get('weight', 1)
                edges.append({
                    "source": center_skill,
                    "target": neighbor,
                    "weight": weight
                })
        
        elif depth == 2:
            # 获取邻居的邻居
            for neighbor in self.graph.neighbors(center_skill):
                nodes.add(neighbor)
                weight = self.graph[center_skill][neighbor].get('weight', 1)
                edges.append({
                    "source": center_skill,
                    "target": neighbor,
                    "weight": weight
                })
                
                for neighbor2 in self.graph.neighbors(neighbor):
                    if neighbor2 != center_skill:
                        nodes.add(neighbor2)
                        weight2 = self.graph[neighbor][neighbor2].get('weight', 1)
                        edges.append({
                            "source": neighbor,
                            "target": neighbor2,
                            "weight": weight2
                        })
        
        # 分类信息
        category_map = {
            'Python': '语言', 'Java': '语言', 'Go': '语言', 'C++': '语言',
            'JavaScript': '语言', 'TypeScript': '语言', 'PHP': '语言', 'Rust': '语言',
            'React': '前端', 'Vue': '前端', 'Angular': '前端', 'Next.js': '前端',
            'Spring Boot': '后端', 'Django': '后端', 'Flask': '后端', 'Express': '后端',
            'MySQL': '数据库', 'PostgreSQL': '数据库', 'MongoDB': '数据库', 'Redis': '数据库',
            'Hadoop': '大数据', 'Spark': '大数据', 'Flink': '大数据', 'Kafka': '大数据',
            'TensorFlow': 'AI', 'PyTorch': 'AI', '机器学习': 'AI', '深度学习': 'AI', 'AI': 'AI',
            'Docker': '运维', 'Kubernetes': '运维', 'Linux': '运维', 'Jenkins': '运维',
            '大数据': '大数据', '前端': '前端', '后端': '后端', '运维': '运维',
        }
        
        node_list = []
        for node in nodes:
            node_list.append({
                "id": node,
                "name": node,
                "category": category_map.get(node, '其他'),
                "is_center": node == center_skill
            })
        
        return {
            "center": center_skill,
            "nodes": node_list,
            "edges": edges,
            "total_nodes": len(node_list),
            "total_edges": len(edges)
        }
    
    def recommend_skill_path(self, current_skills: List[str], target_skill: str) -> List[Dict]:
        """
        推荐技能学习路径
        
        基于当前技能，推荐到达目标技能的最短路径
        """
        path = []
        
        # 找到与目标技能最相关的当前技能
        best_connection = None
        best_score = 0
        
        for skill in current_skills:
            if skill in self.skill_cooccurrence and target_skill in self.skill_cooccurrence[skill]:
                score = self.skill_cooccurrence[skill][target_skill]
                if score > best_score:
                    best_score = score
                    best_connection = skill
        
        if best_connection:
            # 找到中间技能（与两者都相关的技能）
            intermediate = []
            for skill in self.skill_cooccurrence[best_connection]:
                if skill in self.skill_cooccurrence.get(target_skill, {}):
                    score = min(
                        self.skill_cooccurrence[best_connection][skill],
                        self.skill_cooccurrence[target_skill][skill]
                    )
                    intermediate.append({"skill": skill, "relevance": score})
            
            intermediate.sort(key=lambda x: x["relevance"], reverse=True)
            
            path = [
                {"step": 1, "skill": best_connection, "action": "强化", "reason": "与目标技能相关度最高"},
            ]
            
            if intermediate:
                path.append({
                    "step": 2,
                    "skill": intermediate[0]["skill"],
                    "action": "学习",
                    "reason": f"作为{best_connection}和{target_skill}的桥梁"
                })
            
            path.append({
                "step": len(path) + 1,
                "skill": target_skill,
                "action": "目标",
                "reason": "最终目标技能"
            })
        
        return path
    
    def get_popular_skill_combinations(self, limit: int = 10) -> List[Dict]:
        """获取热门技能组合"""
        combinations = []
        
        for skill1, connections in self.skill_cooccurrence.items():
            for skill2, count in connections.items():
                if skill1 < skill2 and count >= 10:  # 避免重复，最少10次共现
                    combinations.append({
                        "skills": [skill1, skill2],
                        "cooccurrence": count,
                        "category": f"{self._get_category(skill1)} + {self._get_category(skill2)}"
                    })
        
        combinations.sort(key=lambda x: x["cooccurrence"], reverse=True)
        return combinations[:limit]
    
    def _get_category(self, skill: str) -> str:
        """获取技能分类"""
        category_map = {
            'Python': '语言', 'Java': '语言', 'Go': '语言',
            'React': '前端', 'Vue': '前端',
            'Spring Boot': '后端', 'Django': '后端',
            'MySQL': '数据库',
            'Docker': '运维', 'Kubernetes': '运维',
        }
        return category_map.get(skill, '其他')

# 服务实例
_skill_network = None

def get_skill_network_service() -> SkillNetworkService:
    """获取技能网络服务实例"""
    global _skill_network
    if _skill_network is None:
        _skill_network = SkillNetworkService()
    return _skill_network
