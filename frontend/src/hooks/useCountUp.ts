import { useState, useEffect, useRef } from 'react';

export function useCountUp(
  end: number,
  duration: number = 2000,
  startOnMount: boolean = true
) {
  const [value, setValue] = useState(0);
  const [isRunning, setIsRunning] = useState(false);
  const startTime = useRef<number | null>(null);
  const rafId = useRef<number | null>(null);

  const start = () => {
    if (isRunning) return;
    setIsRunning(true);
    startTime.current = null;
  };

  useEffect(() => {
    if (!isRunning) {
      if (startOnMount) start();
      return;
    }

    const animate = (timestamp: number) => {
      if (!startTime.current) startTime.current = timestamp;
      const progress = Math.min((timestamp - startTime.current) / duration, 1);
      
      // Ease out cubic
      const eased = 1 - Math.pow(1 - progress, 3);
      setValue(Math.floor(eased * end));

      if (progress < 1) {
        rafId.current = requestAnimationFrame(animate);
      } else {
        setIsRunning(false);
      }
    };

    rafId.current = requestAnimationFrame(animate);

    return () => {
      if (rafId.current) cancelAnimationFrame(rafId.current);
    };
  }, [isRunning, end, duration]);

  useEffect(() => {
    if (startOnMount) start();
  }, [startOnMount]);

  return { value, start, isRunning };
}
