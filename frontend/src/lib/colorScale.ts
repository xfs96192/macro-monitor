import type { Direction } from '@/types';

/**
 * 根据 z-score 和方向返回 CSS HSL 颜色。
 * - positive: z>0 绿，z<0 红
 * - negative: z>0 红，z<0 绿
 * - bipolar: |z| 越大越红，z≈0 绿
 */
export function cellColor(
  zscore: number | null,
  direction: Direction
): { bg: string; fg: string } {
  if (zscore === null || zscore === undefined || isNaN(zscore)) {
    return { bg: '#f3f4f6', fg: '#9ca3af' };
  }
  const z = Math.max(-2.5, Math.min(2.5, zscore));
  let hue: number;
  if (direction === 'positive') {
    hue = 60 + (z * 24);
  } else if (direction === 'negative') {
    hue = 60 - (z * 24);
  } else {
    const az = Math.abs(z);
    hue = 120 - (az * 48);
  }
  hue = Math.max(0, Math.min(120, hue));
  const sat = 55;
  const light = 70 - Math.min(20, Math.abs(z) * 6);
  return {
    bg: `hsl(${hue}, ${sat}%, ${light}%)`,
    fg: light < 50 ? '#fff' : '#111',
  };
}
