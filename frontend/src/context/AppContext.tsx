import { createContext, useContext, useState, type ReactNode } from 'react';

interface AppState {
  selectedIndicator: string | null;
  selectedMarket: string | null;
  activeTab: 'heatmap' | 'relation';
  timeWindow: number;
  setSelectedIndicator: (id: string | null) => void;
  setSelectedMarket: (id: string | null) => void;
  setActiveTab: (t: 'heatmap' | 'relation') => void;
  setTimeWindow: (n: number) => void;
}

const Ctx = createContext<AppState | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [selectedIndicator, setSelectedIndicator] = useState<string | null>(null);
  const [selectedMarket, setSelectedMarket] = useState<string | null>('Y10');
  const [activeTab, setActiveTab] = useState<'heatmap' | 'relation'>('heatmap');
  const [timeWindow, setTimeWindow] = useState<number>(24);

  return (
    <Ctx.Provider value={{
      selectedIndicator, selectedMarket, activeTab, timeWindow,
      setSelectedIndicator, setSelectedMarket, setActiveTab, setTimeWindow,
    }}>
      {children}
    </Ctx.Provider>
  );
}

export function useApp() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
