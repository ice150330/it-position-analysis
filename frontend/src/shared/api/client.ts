import axios, { AxiosError, type AxiosInstance, type AxiosRequestConfig } from 'axios'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

export interface ApiError {
  message: string
  status?: number
  code?: string
}

export class ApiClient {
  private client: AxiosInstance

  constructor(config?: AxiosRequestConfig) {
    this.client = axios.create({
      baseURL: BASE_URL,
      timeout: 30000,
      ...config,
    })

    this.client.interceptors.request.use(
      (config) => {
        // Request logging / auth token injection can go here
        return config
      },
      (error) => Promise.reject(error)
    )

    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        const apiError: ApiError = {
          message: '网络请求失败',
          status: error.response?.status,
          code: error.code,
        }

        if (error.response) {
          apiError.message = (error.response.data as any)?.message || `请求错误: ${error.response.status}`
        } else if (error.request) {
          apiError.message = '服务器无响应，请检查网络连接'
        } else {
          apiError.message = error.message || '请求配置错误'
        }

        return Promise.reject(apiError)
      }
    )
  }

  get<T>(url: string, config?: AxiosRequestConfig) {
    return this.client.get<T>(url, config)
  }

  post<T>(url: string, data?: unknown, config?: AxiosRequestConfig) {
    return this.client.post<T>(url, data, config)
  }

  put<T>(url: string, data?: unknown, config?: AxiosRequestConfig) {
    return this.client.put<T>(url, data, config)
  }

  delete<T>(url: string, config?: AxiosRequestConfig) {
    return this.client.delete<T>(url, config)
  }

  createCancelToken() {
    const controller = new AbortController()
    return {
      token: controller.signal,
      cancel: () => controller.abort(),
    }
  }

  get instance() {
    return this.client
  }
}

export const apiClient = new ApiClient()

// Versioned API clients
export const apiV1 = new ApiClient({ baseURL: `${BASE_URL}/api/v1` })
export const apiV2 = new ApiClient({ baseURL: `${BASE_URL}/api/v2` })
export const apiV2Adv = new ApiClient({ baseURL: `${BASE_URL}/api/v2-adv` })
export const apiV3 = new ApiClient({ baseURL: `${BASE_URL}/api/v3` })
