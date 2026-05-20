import { useEffect, useState, useMemo } from 'react';
import { loadMacroHeatmap, loadMarkets, loadCorrelations } from '@/lib/data';
import type { MacroHeatmapData, MarketsData, CorrelationsData } from '@/types';
import { useApp } from '@/context/AppContext';
import IndicatorPicker from './IndicatorPicker';
import MarketPicker from './MarketPicker';
import DualAxisChart from './DualAxisChart';
import MiniHeatmap from './MiniHeatmap';
import RollingCorrChart from './RollingCorrChart';
import LeadLagBar from './LeadLagBar';

export default function RelationPanel() {
  const { selectedIndicator, selectedMarket } = useApp();
  const [macro, setMacro] = useState<MacroHeatmapData | null>(null);
  const [markets, setMarkets] = useState<MarketsData | null>(null);
  const [corr, setCorr] = useState<CorrelationsData | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([loadMacroHeatmap(), loadMarkets(), loadCorrelations()])
      .then(([m, mk, c]) => { setMacro(m); setMarkets(mk); setCorr(c); })
      .catch(e => setErr(String(e)));
  }, []);

  const indicator = useMemo(
    () => macro?.indicators.find(i => i.id === selectedIndicator) ?? null,
    [macro, selectedIndicator]
  );
  const marketMeta = useMemo(
    () => markets?.markets.find(m => m.id === selectedMarket) ?? null,
    [markets, selectedMarket]
  );

  if (err) return <div className="text-red-600 text-sm">{err}</div>;
  if (!macro || !markets || !corr) return <div className="text-gray-500 text-sm">加载中...</div>;

  return (
    <div className="space-y-3">
      <div className="bg-white border rounded p-3 flex flex-wrap gap-4 items-center">
        <IndicatorPicker indicators={macro.indicators} />
        <MarketPicker markets={markets.markets} />
      </div>

      {!indicator ? (
        <div className="text-gray-500 text-sm p-6 text-center bg-white border rounded">
          请先选择一个宏观指标
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-[1fr_300px] gap-3">
          <div className="space-y-3">
            {marketMeta && (
              <DualAxisChart
                indicator={indicator}
                marketName={marketMeta.name}
                marketSeries={markets.series[marketMeta.id] ?? []}
              />
            )}
            {selectedMarket && (
              <RollingCorrChart data={corr.rolling[indicator.id]?.[selectedMarket] ?? []} />
            )}
            {selectedMarket && (
              <LeadLagBar data={corr.leadlag[indicator.id]?.[selectedMarket] ?? []} />
            )}
          </div>
          <MiniHeatmap
            indicatorId={indicator.id}
            pearsonRow={corr.pearson[indicator.id] ?? {}}
            markets={markets.markets}
          />
        </div>
      )}
    </div>
  );
}
