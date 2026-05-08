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
  ClusterData,
  AnomalyData,
  JobRecommendation,
  MiningInsight,
  CityAnalytics,
  CityDetail,
  NearbyCity,
  TrendCompareResult,
  CompanyItem,
  CompanyDetail,
  JobMatchResult,
  TrendInsightsResult,
  CareerPathResult,
  SalaryNegotiationTips,
  JobFilterInput,
  JobFilterResult,
  V2OverviewResult,
  MapCityDataResult,
} from '@/types';

const BASE_URL = 'http://localhost:8000';

const apiV1 = axios.create({ baseURL: `${BASE_URL}/api/v1`, timeout: 30000 });
const apiV2 = axios.create({ baseURL: `${BASE_URL}/api/v2`, timeout: 30000 });
const apiV2Adv = axios.create({ baseURL: `${BASE_URL}/api/v2-adv`, timeout: 30000 });
const apiV3 = axios.create({ baseURL: `${BASE_URL}/api/v3`, timeout: 30000 });

// ==================== V1 API ====================

// Overview statistics
export const getOverview = (): Promise<{ data: OverviewData }> =>
  apiV1.get('/analysis/overview').then(res => res.data);

// City salary ranking
export const getCitySalary = (limit = 10): Promise<{ data: { cities: CitySalary[] } }> =>
  apiV1.get(`/analysis/city-salary?limit=${limit}`).then(res => res.data);

// Experience-Salary relationship
export const getExpSalary = (): Promise<{ data: { exp_levels: ExpSalary[] } }> =>
  apiV1.get('/analysis/exp-salary').then(res => res.data);

// Technology trends
export const getTechTrends = (limit = 20): Promise<{ data: { keywords: TechTrend[] } }> =>
  apiV1.get(`/analysis/tech-trends?limit=${limit}`).then(res => res.data);

// Salary distribution
export const getSalaryDistribution = (): Promise<{ data: { bins: SalaryDistribution[] } }> =>
  apiV1.get('/analysis/salary-distribution').then(res => res.data);

// Filter options
export const getFilters = (): Promise<{ data: FilterOptions }> =>
  apiV1.get('/data/filters').then(res => res.data);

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
  apiV1.get('/data/jobs', { params }).then(res => res.data);

// ==================== V2 Core API ====================

export const getCompanies = (params: {
  size?: string;
  stage?: string;
  limit?: number;
  offset?: number;
} = {}): Promise<CompanyItem[]> =>
  apiV2.get('/companies', { params }).then(res => res.data);

export const getCompanyDetail = (name: string): Promise<CompanyDetail> =>
  apiV2.get(`/companies/${encodeURIComponent(name)}`).then(res => res.data);

export const getSkillTrend = (name: string, months = 12): Promise<{ skill: string; trend_data: Array<Record<string, any>> }> =>
  apiV2.get(`/skills/${encodeURIComponent(name)}/trend`, { params: { months } }).then(res => res.data);

// ==================== V2 Advanced API ====================

// Salary Prediction V2 (XGBoost)
export const predictSalaryV2 = (data: SalaryPredictV2Input): Promise<SalaryPredictV2Result> =>
  apiV2Adv.post('/predict/salary-v2', data).then(res => res.data);

// Skill Association Network
export const getSkillNetwork = (params: {
  center: string;
  depth?: number;
}): Promise<SkillNetwork> =>
  apiV2Adv.get('/skills/network', { params }).then(res => res.data);

// China Map Heatmap Data
export const getMapHeatmapData = (
  metric: 'avg_salary' | 'job_count' | 'growth_rate' = 'avg_salary'
): Promise<MapHeatmapData> =>
  apiV2Adv.get('/map/heatmap', { params: { metric } }).then(res => res.data);

// Related Skills Recommendation
export const getRelatedSkills = (
  skill: string,
  limit = 5
): Promise<{ skill: string; related: RelatedSkill[] }> =>
  apiV2Adv.get(`/skills/${encodeURIComponent(skill)}/related`, { params: { limit } }).then(res => res.data);

// Hot Skill Combinations
export const getSkillCombinations = (
  limit = 10
): Promise<{ combinations: SkillCombination[] }> =>
  apiV2Adv.get('/skills/combinations', { params: { limit } }).then(res => res.data);

// City detail
export const getCityDetail = (name: string): Promise<CityDetail> =>
  apiV2Adv.get(`/map/city/${encodeURIComponent(name)}`).then(res => res.data);

// Nearby cities
export const getMapNearbyCity = (name: string, radius = 200): Promise<{ center: string; radius: number; cities: NearbyCity[] }> =>
  apiV2Adv.get(`/map/nearby/${encodeURIComponent(name)}`, { params: { radius } }).then(res => res.data);

// ==================== V3 API ====================

// Tech Trend Forecast (Prophet)
export const getTechForecast = (
  skill: string,
  months = 6
): Promise<TechForecast> =>
  apiV3.get('/trends/forecast', { params: { skill, months } }).then(res => res.data);

// Multi-skill trend comparison
export const compareTrends = (
  skills: string[],
  months = 6
): Promise<TrendCompareResult> =>
  apiV3.post('/trends/compare', skills, { params: { months } }).then(res => res.data);

// City analytics
export const getCityAnalytics = (params: { limit?: number } = {}): Promise<{ success: boolean; data: CityAnalytics }> =>
  apiV3.get('/analytics/cities', { params }).then(res => res.data);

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
  const res = await apiV1.post('/mining/predict', data);
  return res.data;
};

// 职位聚类
export const getClusterData = (k = 5): Promise<{ success: boolean; data: ClusterData }> =>
  apiV1.get(`/mining/cluster?n_clusters=${k}`).then(res => res.data);

// 异常检测
export const getAnomalies = (threshold = 1.5): Promise<{ success: boolean; data: AnomalyData }> =>
  apiV1.get(`/mining/anomalies?threshold=${threshold}`).then(res => res.data);

// 职位推荐
export const recommendJobs = (data: {
  query: string;
  top_k?: number;
}): Promise<{ success: boolean; data: { recommendations: JobRecommendation[]; query: string } }> =>
  apiV1.post('/mining/recommend', data).then(res => res.data);

// 智能洞察
export const getMiningInsights = (): Promise<{ success: boolean; data: { insights: MiningInsight[] } }> =>
  apiV1.get('/mining/insights').then(res => res.data);

// ==================== 二期：Insights / Explore API ====================

// BERT/TF-IDF 语义匹配职位
export const matchJobs = (
  query: string,
  top_k: number = 5
): Promise<JobMatchResult> =>
  apiV3.post('/match/jobs', { query, top_k }).then(res => res.data);

// 技术趋势洞察
export const getTrendInsights = (): Promise<TrendInsightsResult> =>
  apiV3.get('/trends/insights').then(res => res.data);

// 职业发展路径
export const getCareerPath = (
  current_role: string,
  target_role: string,
  years_exp: number = 3
): Promise<CareerPathResult> =>
  apiV3.get('/recommend/career-path', {
    params: { current_role, target_role, years_exp },
  }).then(res => res.data);

// 薪资谈判建议
export const getSalaryNegotiationTips = (params: {
  city: string;
  role: string;
  years_exp: number;
  current_salary?: number;
}): Promise<SalaryNegotiationTips> =>
  apiV3.get('/recommend/salary-negotiation', { params }).then(res => res.data);

// 高级职位筛选
export const filterJobs = (
  filter: JobFilterInput,
  limit: number = 20
): Promise<JobFilterResult> =>
  apiV2.post('/jobs/filter', filter, { params: { limit } }).then(res => res.data);

// v2 扩展概览
export const getV2Overview = (): Promise<V2OverviewResult> =>
  apiV2.get('/overview').then(res => res.data);

// 城市地图数据 (含坐标)
export const getMapCityData = (
  metric: 'avg_salary' | 'job_count' | 'growth_rate' = 'avg_salary'
): Promise<MapCityDataResult> =>
  apiV2.get('/map/city-data', { params: { metric } }).then(res => res.data);
