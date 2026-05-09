import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import GlassCard from '@/shared/ui/glass/GlassCard.vue'

describe('GlassCard', () => {
  it('renders with default variant', () => {
    const wrapper = mount(GlassCard, { props: { variant: 'default' } })
    expect(wrapper.find('.glass').exists()).toBe(true)
  })

  it('renders with kpi variant', () => {
    const wrapper = mount(GlassCard, { props: { variant: 'kpi' } })
    expect(wrapper.find('.kpi-card').exists()).toBe(true)
  })

  it('renders with thick variant by default', () => {
    const wrapper = mount(GlassCard)
    expect(wrapper.find('.glass-thick').exists()).toBe(true)
  })

  it('renders slot content', () => {
    const wrapper = mount(GlassCard, {
      slots: { default: 'Test Content' }
    })
    expect(wrapper.text()).toContain('Test Content')
  })
})
