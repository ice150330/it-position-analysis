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
}

// Experience-Salary data
export interface ExpSalary {
  experience: string;
  avg_salary: number;
  count?: number;
}

// Tech trend data
export interface TechTrend {
  tech: string;
  count: number;
  growth_rate?: number;
}

// Salary distribution data
export interface SalaryDistribution {
  range: string;
  count: number;
  percentage?: number;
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
export interface MapHeatmapData {
  city: string;
  value: number;
  metric: 'avg_salary' | 'job_count' | 'growth_rate';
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
