import '@testing-library/jest-dom';
import { cleanup } from '@testing-library/react';
import { afterEach, beforeAll } from 'vitest';

// Cleanup after each test
afterEach(() => {
  cleanup();
});

// Mock requestAnimationFrame
const originalRAF = window.requestAnimationFrame;
const originalCAF = window.cancelAnimationFrame;

beforeAll(() => {
  let currentTime = 0;
  window.requestAnimationFrame = (callback: FrameRequestCallback) => {
    return originalRAF.call(window, (time: number) => {
      currentTime = time;
      callback(time);
    });
  };
  window.cancelAnimationFrame = (id: number) => {
    originalCAF.call(window, id);
  };
});

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: (query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: () => {},
    removeListener: () => {},
    addEventListener: () => {},
    removeEventListener: () => {},
    dispatchEvent: () => {},
  }),
});

// Mock echarts
Object.defineProperty(window, 'echarts', {
  writable: true,
  value: {
    graphic: {
      LinearGradient: class LinearGradient {
        constructor() {}
      },
    },
  },
});

// Mock import.meta.env
Object.defineProperty(import.meta, 'env', {
  value: {
    VITE_API_URL: 'http://localhost:8000/api/v1',
    VITE_API_V2_URL: 'http://localhost:8000/api/v2',
  },
});
