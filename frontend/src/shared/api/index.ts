import { apiV1, apiV2, apiV2Adv, apiV3 } from './client'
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
} from '../types'

// ==================== V1 API ====================

export const getOverview = (): Promise<{ data: OverviewData }> =>
  apiV1.instance.get('/analysis/overview').then(res => res.data)

export const getCitySalary = (limit = 10): Promise<{ data: { cities: CitySalary[] } }> =>
  apiV1.instance.get(`/analysis/city-salary?limit=${limit}`).then(res => res.data)

export const getExpSalary = (): Promise<{ data: { exp_levels: ExpSalary[] } }> =>
  apiV1.instance.get('/analysis/exp-salary').then(res => res.data)

export const getTechTrends = (limit = 20): Promise<{ data: { keywords: TechTrend[] } }> =>
  apiV1.instance.get(`/analysis/tech-trends?limit=${limit}`).then(res => res.data)

export const getSalaryDistribution = (): Promise<{ data: { bins: SalaryDistribution[] } }> =>
  apiV1.instance.get('/analysis/salary-distribution').then(res => res.data)

export const getFilters = (): Promise<{ data: FilterOptions }> =>
  apiV1.instance.get('/data/filters').then(res => res.data)

export const getJobs = (params: {
  page?: number
  page_size?: number
  city?: string
  experience?: string
  education?: string
  tech?: string
  sort_by?: string
} = {}): Promise<{ data: JobsResponse }> =>
  apiV1.instance.get('/data/jobs', { params }).then(res => res.data)

// ==================== V2 Core API ====================

export const getCompanies = (params: {
  size?: string
  stage?: string
  limit?: number
  offset?: number
} = {}): Promise<CompanyItem[]> =>
  apiV2.instance.get('/companies', { params }).then(res => res.data)

export const getCompanyDetail = (name: string): Promise<CompanyDetail> =>
  apiV2.instance.get(`/companies/${encodeURIComponent(name)}`).then(res => res.data)

export const getSkillTrend = (name: string, months = 12): Promise<{ skill: string; trend_data: Array<Record<string, any>> }> =>
  apiV2.instance.get(`/skills/${encodeURIComponent(name)}/trend`, { params: { months } }).then(res => res.data)

// ==================== V2 Advanced API ====================

export const predictSalaryV2 = (data: SalaryPredictV2Input): Promise<SalaryPredictV2Result> =>
  apiV2Adv.instance.post('/predict/salary-v2', data).then(res => res.data)

export const getSkillNetwork = (params: {
  center: string
  depth?: number
}): Promise<SkillNetwork> =>
  apiV2Adv.instance.get('/skills/network', { params }).then(res => res.data)

export const getMapHeatmapData = (
  metric: 'avg_salary' | 'job_count' | 'growth_rate' = 'avg_salary'
): Promise<MapHeatmapData> =>
  apiV2Adv.instance.get('/map/heatmap', { params: { metric } }).then(res => res.data)

export const getRelatedSkills = (
  skill: string,
  limit = 5
): Promise<{ skill: string; related: RelatedSkill[] }> =>
  apiV2Adv.instance.get(`/skills/${encodeURIComponent(skill)}/related`, { params: { limit } }).then(res => res.data)

export const getSkillCombinations = (
  limit = 10
): Promise<{ combinations: SkillCombination[] }> =>
  apiV2Adv.instance.get('/skills/combinations', { params: { limit } }).then(res => res.data)

export const getCityDetail = (name: string): Promise<CityDetail> =>
  apiV2Adv.instance.get(`/map/city/${encodeURIComponent(name)}`).then(res => res.data)

export const getMapNearbyCity = (name: string, radius = 200): Promise<{ center: string; radius: number; cities: NearbyCity[] }> =>
  apiV2Adv.instance.get(`/map/nearby/${encodeURIComponent(name)}`, { params: { radius } }).then(res => res.data)

// ==================== V3 API ====================

export const getTechForecast = (
  skill: string,
  months = 6
): Promise<TechForecast> =>
  apiV3.instance.get('/trends/forecast', { params: { skill, months } }).then(res => res.data)

export const compareTrends = (
  skills: string[],
  months = 6
): Promise<TrendCompareResult> =>
  apiV3.instance.post('/trends/compare', skills, { params: { months } }).then(res => res.data)

export const getCityAnalytics = (params: { limit?: number } = {}): Promise<{ success: boolean; data: CityAnalytics }> =>
  apiV3.instance.get('/analytics/cities', { params }).then(res => res.data)

// ==================== Mining API ====================

export interface MiningPredictResponse {
  success: boolean
  data: {
    predicted_salary: {
      min: number
      max: number
      expected: number
    }
    confidence: number
  }
}

export const miningPredict = async (data: {
  experience: number
  education: number
  tech_stack: string[]
  city: string
}): Promise<MiningPredictResponse> => {
  const res = await apiV1.instance.post('/mining/predict', data)
  return res.data
}

export const getClusterData = (k = 5): Promise<{ success: boolean; data: ClusterData }> =>
  apiV1.instance.get(`/mining/cluster?n_clusters=${k}`).then(res => res.data)

export const getAnomalies = (threshold = 1.5): Promise<{ success: boolean; data: AnomalyData }> =>
  apiV1.instance.get(`/mining/anomalies?threshold=${threshold}`).then(res => res.data)

export const recommendJobs = (data: {
  query: string
  top_k?: number
}): Promise<{ success: boolean; data: { recommendations: JobRecommendation[]; query: string } }> =>
  apiV1.instance.post('/mining/recommend', data).then(res => res.data)

export const getMiningInsights = (): Promise<{ success: boolean; data: { insights: MiningInsight[] } }> =>
  apiV1.instance.get('/mining/insights').then(res => res.data)

// ==================== Insights / Explore API ====================

export const matchJobs = (
  query: string,
  top_k: number = 5
): Promise<JobMatchResult> =>
  apiV3.instance.post('/match/jobs', { query, top_k }).then(res => res.data)

export const getTrendInsights = (): Promise<TrendInsightsResult> =>
  apiV3.instance.get('/trends/insights').then(res => res.data)

export const getCareerPath = (
  current_role: string,
  target_role: string,
  years_exp: number = 3
): Promise<CareerPathResult> =>
  apiV3.instance.get('/recommend/career-path', {
    params: { current_role, target_role, years_exp },
  }).then(res => res.data)

export const getSalaryNegotiationTips = (params: {
  city: string
  role: string
  years_exp: number
  current_salary?: number
}): Promise<SalaryNegotiationTips> =>
  apiV3.instance.get('/recommend/salary-negotiation', { params }).then(res => res.data)

export const filterJobs = (
  filter: JobFilterInput,
  limit: number = 20
): Promise<JobFilterResult> =>
  apiV2.instance.post('/jobs/filter', filter, { params: { limit } }).then(res => res.data)

export const getV2Overview = (): Promise<V2OverviewResult> =>
  apiV2.instance.get('/overview').then(res => res.data)

export const getMapCityData = (
  metric: 'avg_salary' | 'job_count' | 'growth_rate' = 'avg_salary'
): Promise<MapCityDataResult> =>
  apiV2.instance.get('/map/city-data', { params: { metric } }).then(res => res.data)
