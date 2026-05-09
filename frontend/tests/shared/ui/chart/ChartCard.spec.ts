import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import ChartCard from '@/shared/ui/chart/ChartCard.vue'
import { TrendingUp } from 'lucide-vue-next'

describe('ChartCard', () => {
  it('renders title and icon', () => {
    const wrapper = mount(ChartCard, {
      props: { title: 'Test Chart', icon: TrendingUp }
    })
    expect(wrapper.text()).toContain('Test Chart')
  })

  it('shows loading state', () => {
    const wrapper = mount(ChartCard, {
      props: { title: 'Test', icon: TrendingUp, loading: true }
    })
    expect(wrapper.find('.animate-pulse').exists()).toBe(true)
  })

  it('shows error state', () => {
    const wrapper = mount(ChartCard, {
      props: { title: 'Test', icon: TrendingUp, error: 'Failed' }
    })
    expect(wrapper.text()).toContain('Failed')
    expect(wrapper.text()).toContain('加载失败')
  })
})
