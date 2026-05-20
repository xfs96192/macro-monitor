import type { MarketMeta } from '@/types';
import { useApp } from '@/context/AppContext';
import { fmtNum } from '@/lib/utils';

interface Props {
  indicatorId: string;
  pearsonRow: Record<string, number | null>;
  markets: MarketMeta[];
}

function barColor(rho: number | null): string {
  if (rho === null) return '#e5e7eb';
  const v = Math.max(-1, Math.min(1, rho));
  const hue = v >= 0 ? 220 : 0;
  const alpha = Math.abs(v).toFixed(2);
  return `hsla(${hue}, 75%, 55%, ${alpha})`;
}

export default function MiniHeatmap({ indicatorId, pearsonRow, markets }: Props) {
  const { selectedMarket, setSelectedMarket } = useApp();
  const sorted = [...markets].sort((a, b) => {
    const va = pearsonRow[a.id] ?? -2;
    const vb = pearsonRow[b.id] ?? -2;
    return Math.abs(vb) - Math.abs(va);
  });

  return (
    <div className="bg-white border rounded p-2 text-xs">
      <div className="font-semibold mb-1">与各市场标的相关性</div>
      <div className="text-[10px] text-gray-500 mb-2">指标 {indicatorId}，按 |ρ| 排序</div>
      <ul className="space-y-0.5">
        {sorted.map(m => {
          const rho = pearsonRow[m.id];
          const active = selectedMarket === m.id;
          const w = rho != null ? Math.abs(rho) * 100 : 0;
          return (
            <li
              key={m.id}
              onClick={() => setSelectedMarket(m.id)}
              className={`relative cursor-pointer px-1 py-0.5 rounded hover:bg-gray-100 ${active ? 'bg-yellow-50 ring-1 ring-yellow-400' : ''}`}
            >
              <div className="flex items-center justify-between">
                <span className="text-gray-700">{m.name}</span>
                <span className="tabular-nums">{rho != null ? fmtNum(rho) : '—'}</span>
              </div>
              <div className="h-1 rounded overflow-hidden bg-gray-100">
                <div style={{ width: `${w}%`, background: barColor(rho ?? null), height: '100%' }} />
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
