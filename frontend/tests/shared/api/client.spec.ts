import { describe, it, expect } from 'vitest'
import { apiClient, ApiClient } from '@/shared/api/client'

describe('ApiClient', () => {
  it('creates cancel token', () => {
    const client = new ApiClient()
    const { token, cancel } = client.createCancelToken()
    expect(token).toBeDefined()
    expect(typeof cancel).toBe('function')
  })

  it('exports shared apiClient instance', () => {
    expect(apiClient).toBeDefined()
  })
})
