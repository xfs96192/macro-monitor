import { Fragment, useEffect, useState, useMemo } from 'react';
import { loadMacroHeatmap } from '@/lib/data';
import type { MacroHeatmapData, MacroIndicator } from '@/types';
import { useApp } from '@/context/AppContext';
import { fmtMonth } from '@/lib/utils';
import IndicatorRow from './IndicatorRow';
import TimeRangePicker from './TimeRangePicker';

export default function MacroHeatmap() {
  const { timeWindow } = useApp();
  const [data, setData] = useState<MacroHeatmapData | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    loadMacroHeatmap().then(setData).catch(e => setErr(String(e)));
  }, []);

  const dateColumns = useMemo(() => {
    if (!data) return [] as string[];
    const set = new Set<string>();
    data.indicators.forEach(ind => ind.series.forEach(p => set.add(p.date)));
    return Array.from(set).sort().slice(-timeWindow);
  }, [data, timeWindow]);

  const grouped = useMemo(() => {
    if (!data) return [] as { group: string; items: MacroIndicator[] }[];
    const order: string[] = [];
    const map = new Map<string, MacroIndicator[]>();
    data.indicators.forEach(ind => {
      if (!map.has(ind.group)) { map.set(ind.group, []); order.push(ind.group); }
      map.get(ind.group)!.push(ind);
    });
    return order.map(g => ({ group: g, items: map.get(g)! }));
  }, [data]);

  if (err) return <div className="text-red-600 text-sm">{err}</div>;
  if (!data) return <div className="text-gray-500 text-sm">加载中...</div>;

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="font-semibold">宏观数据跟踪 · 截至 {data.as_of}</h2>
        <TimeRangePicker />
      </div>

      <div className="overflow-auto bg-white border rounded">
        <table className="text-xs tabular-nums">
          <thead className="sticky top-0 bg-gray-50 z-20">
            <tr>
              <th className="sticky left-0 bg-gray-50 z-30 px-2 py-1 text-left border-r">指标</th>
              {dateColumns.map(d => (
                <th key={d} className="px-1 py-1 text-center font-normal text-gray-600 min-w-[44px]">
                  {fmtMonth(d)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {grouped.map(({ group, items }) => (
              <Fragment key={group}>
                <tr className="bg-gray-100">
                  <td colSpan={dateColumns.length + 1} className="px-2 py-1 text-xs font-semibold text-gray-700">
                    {group}
                  </td>
                </tr>
                {items.map(ind => (
                  <IndicatorRow key={ind.id} indicator={ind} dateColumns={dateColumns} />
                ))}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
