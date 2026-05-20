export type Direction = 'positive' | 'negative' | 'bipolar';

export interface MacroSeriesPoint {
  date: string;
  value: number | null;
  zscore: number | null;
  pct: number | null;
}

export interface MacroIndicator {
  id: string;
  name: string;
  group: string;
  direction: Direction;
  unit: string;
  frequency: string;
  bipolar_center?: number | null;
  series: MacroSeriesPoint[];
}

export interface MacroHeatmapData {
  as_of: string;
  indicators: MacroIndicator[];
}

export interface MarketMeta {
  id: string;
  name: string;
  group: string;
  unit: string;
}

export interface MarketSeriesPoint {
  date: string;
  value: number;
}

export interface MarketsData {
  as_of: string;
  markets: MarketMeta[];
  series: Record<string, MarketSeriesPoint[]>;
}

export interface RollingPoint { date: string; rho: number; }
export interface LeadLagPoint { lag: number; rho: number; }

export interface CorrelationsData {
  indicators: string[];
  markets: string[];
  pearson: Record<string, Record<string, number | null>>;
  rolling: Record<string, Record<string, RollingPoint[]>>;
  leadlag: Record<string, Record<string, LeadLagPoint[]>>;
}
