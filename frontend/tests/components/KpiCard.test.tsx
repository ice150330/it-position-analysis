import React from 'react';
import { render, screen, waitFor, act } from '@testing-library/react';
import { vi } from 'vitest';
import KpiCard from '../../src/components/KpiCard';
import { IconBriefcase } from '../../src/icons';

describe('KpiCard Component', () => {
  beforeEach(() => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  const defaultProps = {
    title: '总职位数',
    value: 12345,
    icon: <IconBriefcase size={24} />,
    glowColor: 'aurora' as const,
  };

  it('renders title correctly', async () => {
    render(<KpiCard {...defaultProps} />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    expect(screen.getByText('总职位数')).toBeInTheDocument();
  });

  it('renders value correctly', async () => {
    render(<KpiCard {...defaultProps} />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    expect(screen.getByText('12,345')).toBeInTheDocument();
  });

  it('renders with suffix', async () => {
    render(<KpiCard {...defaultProps} suffix="条" />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    expect(screen.getByText('条')).toBeInTheDocument();
  });

  it('renders with prefix', async () => {
    render(<KpiCard {...defaultProps} prefix="¥" value={1000} />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    expect(screen.getByText('¥')).toBeInTheDocument();
  });

  it('renders trend when provided', async () => {
    render(<KpiCard {...defaultProps} trend={12.5} />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    expect(screen.getByText('12.5%')).toBeInTheDocument();
  });

  it('renders icon', async () => {
    const { container } = render(<KpiCard {...defaultProps} />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    const iconElement = container.querySelector('svg');
    expect(iconElement).toBeInTheDocument();
  });

  it('renders with different glow colors', async () => {
    const { rerender } = render(<KpiCard {...defaultProps} glowColor="aurora" />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    expect(screen.getByText('总职位数')).toBeInTheDocument();

    rerender(<KpiCard {...defaultProps} glowColor="purple" />);
    expect(screen.getByText('总职位数')).toBeInTheDocument();

    rerender(<KpiCard {...defaultProps} glowColor="pink" />);
    expect(screen.getByText('总职位数')).toBeInTheDocument();

    rerender(<KpiCard {...defaultProps} glowColor="orange" />);
    expect(screen.getByText('总职位数')).toBeInTheDocument();

    rerender(<KpiCard {...defaultProps} glowColor="green" />);
    expect(screen.getByText('总职位数')).toBeInTheDocument();
  });

  it('handles zero value', async () => {
    render(<KpiCard {...defaultProps} value={0} />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    expect(screen.getByText('0')).toBeInTheDocument();
  });

  it('handles large numbers', async () => {
    render(<KpiCard {...defaultProps} value={999999} />);
    act(() => {
      vi.advanceTimersByTime(3000);
    });
    expect(screen.getByText('999,999')).toBeInTheDocument();
  });
});
