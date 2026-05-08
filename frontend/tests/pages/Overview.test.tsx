import React from 'react';
import { render, screen, waitFor, act } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { vi } from 'vitest';
import Overview from '../../src/pages/Overview';
import * as api from '../../src/services/api';

// Mock the API calls
vi.mock('../../src/services/api', () => ({
  getOverview: vi.fn(),
  getCitySalary: vi.fn(),
  getTechTrends: vi.fn(),
  getJobs: vi.fn(),
}));

// API returns { data: {...} } structure
const mockApiOverview = {
  data: {
    total_jobs: 12580,
    total_companies: 3250,
    top_city: '北京',
    avg_salary: 18500,
    city_count: 45,
  },
};

const mockApiCitySalary = {
  data: [
    { city: '北京', avg_salary: 25000 },
    { city: '上海', avg_salary: 24000 },
    { city: '深圳', avg_salary: 23000 },
  ],
};

const mockApiTechTrends = {
  data: [
    { tech: 'Python', count: 1200 },
    { tech: 'JavaScript', count: 1100 },
    { tech: 'Java', count: 900 },
  ],
};

const mockApiJobs = {
  data: {
    jobs: [
      { job_name: '前端工程师', company_name: '字节跳动', area: '北京', salary_display: '25k-40k' },
      { job_name: '后端工程师', company_name: '腾讯', area: '深圳', salary_display: '20k-35k' },
    ],
  },
};

const renderWithRouter = (ui: React.ReactElement) => {
  return render(<BrowserRouter>{ui}</BrowserRouter>);
};

describe('Overview Page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.useFakeTimers({ shouldAdvanceTime: true });
    (api.getOverview as any).mockImplementation(() => Promise.resolve(mockApiOverview));
    (api.getCitySalary as any).mockImplementation(() => Promise.resolve(mockApiCitySalary));
    (api.getTechTrends as any).mockImplementation(() => Promise.resolve(mockApiTechTrends));
    (api.getJobs as any).mockImplementation(() => Promise.resolve(mockApiJobs));
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('renders page container', async () => {
    renderWithRouter(<Overview />);

    await act(async () => {
      await vi.runAllTimersAsync();
    });

    await waitFor(() => {
      expect(screen.getByText('总职位数')).toBeInTheDocument();
    }, { timeout: 3000 });
  });

  it('renders first two KPI cards', async () => {
    renderWithRouter(<Overview />);

    await act(async () => {
      await vi.runAllTimersAsync();
    });

    await waitFor(() => {
      expect(screen.getByText('总职位数')).toBeInTheDocument();
      expect(screen.getByText('平均薪资')).toBeInTheDocument();
    }, { timeout: 3000 });
  });

  it('displays numeric data values', async () => {
    renderWithRouter(<Overview />);

    await act(async () => {
      await vi.runAllTimersAsync();
    });

    await waitFor(() => {
      expect(screen.getByText('12,580')).toBeInTheDocument();
    }, { timeout: 3000 });
  });

  it('renders navigation links', async () => {
    renderWithRouter(<Overview />);

    await act(async () => {
      await vi.runAllTimersAsync();
    });

    await waitFor(() => {
      const links = screen.getAllByRole('link');
      expect(links.length).toBeGreaterThan(0);
    }, { timeout: 3000 });
  });
});
