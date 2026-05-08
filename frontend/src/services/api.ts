import axios from 'axios';
import type {
  OverviewData,
  CitySalary,
  ExpSalary,
  TechTrend,
  SalaryDistribution,
  JobsResponse,
  FilterOptions,
  SalaryPredictV2Input,
  SalaryPredictV2Result,
  SkillNetwork,
  TechForecast,
  RelatedSkill,
  SkillCombination,
  MapHeatmapData,
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
const API_V2_URL = import.meta.env.VITE_API_V2_URL || 'http://localhost:8000/api/v2';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

const apiV2 = axios.create({
  baseURL: API_V2_URL,
  timeout: 30000,
});

// ==================== V1 API ====================

// Overview statistics
export const getOverview = (): Promise<{ data: OverviewData }> =>
  api.get('/analysis/overview').then(res => res.data);

// City salary ranking
export const getCitySalary = (limit = 10): Promise<{ data: { cities: CitySalary[] } }> =>
  api.get(`/analysis/city-salary?limit=${limit}`).then(res => res.data);

// Experience-Salary relationship
export const getExpSalary = (): Promise<{ data: { exp_levels: ExpSalary[] } }> =>
  api.get('/analysis/exp-salary').then(res => res.data);

// Technology trends
export const getTechTrends = (limit = 20): Promise<{ data: { keywords: TechTrend[] } }> =>
  api.get(`/analysis/tech-trends?limit=${limit}`).then(res => res.data);

// Salary distribution
export const getSalaryDistribution = (): Promise<{ data: { bins: SalaryDistribution[] } }> =>
  api.get('/analysis/salary-distribution').then(res => res.data);

// Filter options
export const getFilters = (): Promise<{ data: FilterOptions }> =>
  api.get('/data/filters').then(res => res.data);

// Job listings
export const getJobs = (params: {
  page?: number;
  page_size?: number;
  city?: string;
  experience?: string;
  education?: string;
  tech?: string;
  sort_by?: string;
} = {}): Promise<{ data: JobsResponse }> =>
  api.get('/data/jobs', { params }).then(res => res.data);

// ==================== V2 API - Phase 2 ====================
// Note: Paths match actual backend routes in v2_advanced.py

// Salary Prediction V2 (XGBoost) - Backend: POST /api/v2/predict/salary-v2
export const predictSalaryV2 = (data: SalaryPredictV2Input): Promise<{ data: SalaryPredictV2Result }> =>
  apiV2.post('/predict/salary-v2', data).then(res => res.data);

// Tech Trend Forecast - Backend: GET /api/v2/trends/forecast
export const getTechForecast = (
  skill: string,
  months = 6
): Promise<{ data: TechForecast }> =>
  apiV2.get('/trends/forecast', {
    params: { skill, months },
  }).then(res => res.data);

// Skill Association Network - Backend: GET /api/v2/skills/network
export const getSkillNetwork = (params: {
  center: string;
  depth?: number;
}): Promise<{ data: SkillNetwork }> =>
  apiV2.get('/skills/network', { params }).then(res => res.data);

// China Map Heatmap Data - Backend: GET /api/v2/map/heatmap
export const getMapHeatmapData = (
  metric: 'avg_salary' | 'job_count' | 'growth_rate' = 'avg_salary'
): Promise<{ data: MapHeatmapData[] }> =>
  apiV2.get('/map/heatmap', {
    params: { metric },
  }).then(res => res.data);

// Related Skills Recommendation - Backend: GET /api/v2/skills/{skill}/related
export const getRelatedSkills = (
  skill: string,
  limit = 5
): Promise<{ data: RelatedSkill[] }> =>
  apiV2.get(`/skills/${encodeURIComponent(skill)}/related`, {
    params: { limit },
  }).then(res => res.data);

// Hot Skill Combinations - Backend: GET /api/v2/skills/combinations
export const getSkillCombinations = (
  limit = 10
): Promise<{ data: SkillCombination[] }> =>
  apiV2.get('/skills/combinations', { params: { limit } }).then(res => res.data);

// ==================== Mining API ====================

export interface MiningPredictResponse {
  success: boolean;
  data: {
    predicted_salary: {
      min: number;
      max: number;
      expected: number;
    };
    confidence: number;
  };
}

export const miningPredict = async (data: {
  experience: number;
  education: number;
  tech_stack: string[];
  city: string;
}): Promise<MiningPredictResponse> => {
  const res = await fetch('/api/v1/mining/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
    signal: AbortSignal.timeout(30000),
  });
  return res.json();
};
