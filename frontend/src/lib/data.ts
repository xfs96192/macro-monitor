import type { MacroHeatmapData, MarketsData, CorrelationsData } from '@/types';

export async function loadMacroHeatmap(): Promise<MacroHeatmapData> {
  const res = await fetch('/data/macro_heatmap.json');
  if (!res.ok) throw new Error('failed to load macro_heatmap.json');
  return res.json();
}

export async function loadMarkets(): Promise<MarketsData> {
  const res = await fetch('/data/markets.json');
  if (!res.ok) throw new Error('failed to load markets.json');
  return res.json();
}

export async function loadCorrelations(): Promise<CorrelationsData> {
  const res = await fetch('/data/correlations.json');
  if (!res.ok) throw new Error('failed to load correlations.json');
  return res.json();
}
