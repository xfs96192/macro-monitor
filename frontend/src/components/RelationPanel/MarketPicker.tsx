import type { MarketMeta } from '@/types';
import { useApp } from '@/context/AppContext';

interface Props { markets: MarketMeta[]; }

export default function MarketPicker({ markets }: Props) {
  const { selectedMarket, setSelectedMarket } = useApp();
  return (
    <div className="flex items-center gap-2">
      <label className="text-xs text-gray-500">市场标的:</label>
      <select
        className="text-sm border rounded px-2 py-1 min-w-[180px]"
        value={selectedMarket ?? ''}
        onChange={e => setSelectedMarket(e.target.value || null)}
      >
        <option value="">-- 选择 --</option>
        {markets.map(m => (
          <option key={m.id} value={m.id}>
            [{m.group}] {m.name}
          </option>
        ))}
      </select>
    </div>
  );
}
