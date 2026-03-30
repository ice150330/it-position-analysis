import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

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
