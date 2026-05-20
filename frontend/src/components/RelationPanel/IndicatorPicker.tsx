import type { MacroIndicator } from '@/types';
import { useApp } from '@/context/AppContext';

interface Props { indicators: MacroIndicator[]; }

export default function IndicatorPicker({ indicators }: Props) {
  const { selectedIndicator, setSelectedIndicator } = useApp();
  return (
    <div className="flex items-center gap-2">
      <label className="text-xs text-gray-500">宏观指标:</label>
      <select
        className="text-sm border rounded px-2 py-1 min-w-[220px]"
        value={selectedIndicator ?? ''}
        onChange={e => setSelectedIndicator(e.target.value || null)}
      >
        <option value="">-- 选择 --</option>
        {indicators.map(ind => (
          <option key={ind.id} value={ind.id}>
            [{ind.group}] {ind.name}
          </option>
        ))}
      </select>
    </div>
  );
}
