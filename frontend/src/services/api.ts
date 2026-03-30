import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
const API_V2_URL = import.meta.env.VITE_API_V2_URL || 'http://localhost:8000/api/v2';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

const apiV2 = axios.create({
  baseURL: API_V2_URL,
  timeout: 10000,
});

// ==================== V1 API ====================

// 概览统计
export const getOverview = () => api.get('/analysis/overview').then(res => res.data);

// 城市薪资
export const getCitySalary = (limit = 10) => 
  api.get(`/analysis/city-salary?limit=${limit}`).then(res => res.data);

// 经验薪资
export const getExpSalary = () => 
  api.get('/analysis/exp-salary').then(res => res.data);

// 技术趋势
export const getTechTrends = (limit = 20) => 
  api.get(`/analysis/tech-trends?limit=${limit}`).then(res => res.data);

// 薪资分布
export const getSalaryDistribution = () => 
  api.get('/analysis/salary-distribution').then(res => res.data);

// 筛选器选项
export const getFilters = () => 
  api.get('/data/filters').then(res => res.data);

// 职位列表
export const getJobs = (params: any = {}) => 
  api.get('/data/jobs', { params }).then(res => res.data);

// ==================== V2 API - Phase 2 ====================

// 薪资预测 V2 (XGBoost)
export const predictSalaryV2 = (data: {
  city: string;
  experience: string;
  education: string;
  company_size: string;
  skills: string[];
  job_type?: string;
}) => apiV2.post('/predict/salary-v2', data).then(res => res.data);

// 技术趋势预测 (Prophet)
export const getTechForecast = (skillName: string, monthsAhead = 6) => 
  apiV2.post('/trends/tech-forecast', { 
    skill_name: skillName, 
    months_ahead: monthsAhead 
  }).then(res => res.data);

// 技能关联网络
export const getSkillNetwork = (params: {
  center_skill?: string;
  depth?: number;
  min_correlation?: number;
} = {}) => 
  apiV2.get('/graph/skill-network', { params }).then(res => res.data);

// 中国地图热力图数据
export const getMapHeatmapData = (metric: 'avg_salary' | 'job_count' = 'avg_salary', jobType?: string) => 
  apiV2.get('/map/heatmap', { 
    params: { 
      metric, 
      job_type: jobType 
    } 
  }).then(res => res.data);

// 智能推荐
export const getRecommendations = (params: {
  user_skills?: string;
  target_city?: string;
  limit?: number;
} = {}) => 
  apiV2.get('/recommendations', { params }).then(res => res.data);
