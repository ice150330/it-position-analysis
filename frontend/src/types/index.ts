// API Response types
export interface ApiResponse<T> {
  data: T;
  message?: string;
  success?: boolean;
}

// Overview data
export interface OverviewData {
  total_jobs: number;
  total_companies: number;
  top_city: string;
  avg_salary: number;
  city_count: number;
}

// City salary data
export interface CitySalary {
  city: string;
  avg_salary: number;
  job_count?: number;
  median_salary?: number;
  min_salary?: number;
  max_salary?: number;
}

// Experience-Salary data
export interface ExpSalary {
  exp: string;
  avg_salary: number;
  job_count?: number;
  median_salary?: number;
}

// Tech trend data
export interface TechTrend {
  keyword: string;
  count: number;
  avg_salary?: number;
  category?: string;
}

// Salary distribution data
export interface SalaryDistribution {
  range: string;
  count: number;
  start?: number;
  end?: number;
}

// Job listing
export interface Job {
  job_name: string;
  company_name: string;
  area: string;
  salary_display: string;
  salary_min?: number;
  salary_max?: number;
  experience?: string;
  education?: string;
  tech_stack?: string[];
  company_size?: string;
  remote_work?: boolean;
  publish_date?: string;
  welfare?: string[];
  job_url?: string;
}

// Jobs response
export interface JobsResponse {
  jobs: Job[];
  total: number;
  page: number;
  page_size: number;
}

// Filter options
export interface FilterOptions {
  cities: string[];
  experiences: string[];
  educations: string[];
  salaries: string[];
  company_sizes: string[];
  techs: string[];
}

// V2 API Types - Salary Prediction
export interface SalaryPredictV2Input {
  experience: number;
  education: number;
  city: string;
  tech_stack: string[];
  company_size?: string;
  remote_work?: boolean;
}

export interface SalaryPredictV2Result {
  predicted_salary: {
    min: number;
    max: number;
    expected: number;
  };
  confidence: number;
  factors?: Record<string, number>;
}

// V2 API Types - Skill Network
export interface SkillNode {
  skill: string;
  count: number;
  category?: string;
}

export interface SkillEdge {
  source: string;
  target: string;
  weight: number;
}

export interface SkillNetwork {
  nodes: SkillNode[];
  edges: SkillEdge[];
}

// V2 API Types - Tech Forecast
export interface TechForecast {
  skill: string;
  forecasts: Array<{
    month: string;
    predicted_count: number;
    confidence: number;
  }>;
}

// V2 API Types - Related Skills
export interface RelatedSkill {
  skill: string;
  relevance: number;
  count: number;
}

// V2 API Types - Skill Combinations
export interface SkillCombination {
  skills: string[];
  count: number;
  avg_salary?: number;
}

// V2 API Types - Map Heatmap
export interface MapHeatmapItem {
  name: string;
  value: number;
  lng: number;
  lat: number;
  level?: number;
  job_count?: number;
  avg_salary?: number;
  salary_range?: number;
}

export interface MapHeatmapData {
  metric: 'avg_salary' | 'job_count' | 'growth_rate';
  is_mock?: boolean;
  data: MapHeatmapItem[];
  total_cities?: number;
}

// Mining API Types
export interface MiningPredictResult {
  predicted_salary: {
    min: number;
    max: number;
    expected: number;
  };
  confidence: number;
}

export interface MiningFormValues {
  experience: number;
  education: number;
  city: string;
  tech?: string[];
}

// 数据挖掘 - 聚类
export interface ClusterPoint {
  x: number;
  y: number;
  cluster: number;
  job_name: string;
  salary: number;
  city: string;
}

export interface ClusterInfo {
  cluster_id: number;
  count: number;
  avg_salary: number;
  salary_range: { min: number; max: number };
  exp_distribution: Record<string, number>;
  top_keywords: string[];
  sample_jobs: Array<{ job_name: string; company_name: string; salary_avg: number }>;
}

export interface ClusterData {
  clusters: ClusterInfo[];
  scatter_data: ClusterPoint[];
  n_clusters: number;
}

// 数据挖掘 - 异常检测
export interface AnomalyJob {
  job_name: string;
  company_name: string;
  area: string;
  salary: number;
  exp: string;
  reason: string;
}

export interface AnomalyData {
  high: AnomalyJob[];
  low: AnomalyJob[];
}

// 数据挖掘 - 职位推荐
export interface JobRecommendation {
  job_id: number;
  job_name: string;
  company_name: string;
  salary: number;
  area: string;
  experience: string;
  similarity: number;
  tech_keywords: string[];
}

// 数据挖掘 - 洞察
export interface MiningInsight {
  type: 'success' | 'info' | 'warning' | 'error';
  title: string;
  content: string;
  icon: string;
}

// 城市分析
export interface CityAnalyticsItem {
  city: string;
  avg_salary: number;
  median_salary: number;
  min_salary: number;
  max_salary: number;
  job_count: number;
  exp_distribution: Record<string, number>;
}

export interface CityAnalytics {
  cities: CityAnalyticsItem[];
  total: number;
}

export interface CityDetail {
  city: string;
  coordinates: Record<string, number>;
  statistics: Record<string, number>;
  top_jobs: Array<Record<string, any>>;
  exp_distribution: Array<Record<string, any>>;
}

export interface NearbyCity {
  name: string;
  distance: number;
  coordinates: Record<string, number>;
}

// 技术趋势对比
export interface TrendCompareResult {
  skills: string[];
  historical?: Array<Record<string, any>>;
  forecast?: Array<Record<string, any>>;
  [key: string]: any;
}

// 公司
export interface CompanyItem {
  id: number;
  name: string;
  size: string;
  stage: string;
  industry: string;
  avg_salary: number;
  job_count: number;
  rating: number;
}

export interface CompanyDetail {
  company: Record<string, any>;
  top_jobs: Array<Record<string, any>>;
}

// ==================== 二期：Insights / Explore 类型 ====================

// BERT/TF-IDF 智能匹配结果
export interface JobMatchItem {
  job_id?: number;
  job_name: string;
  company_name?: string;
  area?: string;
  salary?: number;
  salary_avg?: number;
  similarity: number;
  tech_keywords?: string[];
  [key: string]: any;
}

export interface JobMatchResult {
  query: string;
  matches: JobMatchItem[];
  total: number;
  model: 'BERT' | 'TF-IDF' | string;
}

// 趋势洞察单项
export interface TrendInsightItem {
  skill: string;
  trend?: 'rising' | 'stable' | 'declining' | string;
  growth_rate?: number;
  current_count?: number;
  predicted_count?: number;
  insight?: string;
  [key: string]: any;
}

export interface TrendInsightsResult {
  insights?: TrendInsightItem[];
  hot_skills?: TrendInsightItem[];
  [key: string]: any;
}

// 职业路径推荐
export interface CareerPathStep {
  step: number;
  skill: string;
  action: string;
  reason: string;
}

export interface CareerPathTopSkill {
  skill: string;
  count: number;
}

export interface CareerPathSalaryRange {
  min: number;
  avg: number;
  max: number;
  sample_size: number;
}

export interface CareerPathResult {
  is_mock: boolean;
  current_role: string;
  target_role: string;
  current_level: string;
  years_experience: number;
  current_skills: string[];
  target_skills: string[];
  skill_gaps: string[];
  steps: CareerPathStep[];
  top_skills_for_target: CareerPathTopSkill[];
  estimated_salary_range: CareerPathSalaryRange;
  estimated_time: string;
}

// 薪资谈判建议
export interface SalaryNegotiationTips {
  city: string;
  role: string;
  years_experience: number;
  current_salary: number | null;
  market_data: {
    avg_salary: number;
    max_salary: number;
    sample_size: number;
  };
  suggested_range: {
    min: number;
    max: number;
    target: number;
  };
  negotiation_tips: string[];
}

// 高级职位筛选
export interface JobFilterInput {
  city?: string;
  experience?: string;
  education?: string;
  company_size?: string;
  remote_work?: boolean;
  skills?: string[];
  salary_min?: number;
  salary_max?: number;
}

export interface JobFilterResult {
  total: number;
  jobs: Array<Record<string, any>>;
}

// v2 Overview
export interface V2OverviewResult {
  statistics: {
    total_jobs: number;
    total_companies: number;
    avg_salary: number;
    remote_avg_salary: number;
  };
  top_cities: Array<{ area: string; count: number }>;
  top_skills: Array<{ name: string; popularity: number }>;
  company_size_distribution: Array<{ size: string; count: number }>;
}

// v2 城市地图
export interface MapCityDataItem {
  name: string;
  value: number;
  lng: number;
  lat: number;
  job_count: number;
  avg_salary: number;
}

export interface MapCityDataResult {
  metric: 'avg_salary' | 'job_count' | 'growth_rate';
  data: MapCityDataItem[];
}

// 福利统计项
export interface WelfareItem {
  name: string;
  count: number;
  percentage: number;
}
