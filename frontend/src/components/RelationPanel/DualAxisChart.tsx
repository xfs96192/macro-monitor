import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import type { MacroIndicator, MarketSeriesPoint } from '@/types';
import { fmtNum, fmtMonth } from '@/lib/utils';

interface Props {
  indicator: MacroIndicator;
  marketName: string;
  marketSeries: MarketSeriesPoint[];
}

export default function DualAxisChart({ indicator, marketName, marketSeries }: Props) {
  const marketMonthly = new Map<string, number>();
  marketSeries.forEach(p => {
    const ym = p.date.slice(0, 7);
    marketMonthly.set(ym, p.value);
  });

  const merged = indicator.series.map(p => ({
    date: p.date,
    macro: p.value,
    market: marketMonthly.get(p.date.slice(0, 7)) ?? null,
  }));

  return (
    <div className="h-[320px] bg-white border rounded p-2">
      <div className="text-xs text-gray-600 mb-1">
        {indicator.name} vs {marketName}
      </div>
      <ResponsiveContainer width="100%" height="92%">
        <LineChart data={merged} margin={{ top: 6, right: 40, left: 8, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
          <XAxis
            dataKey="date"
            tickFormatter={fmtMonth}
            interval="preserveStartEnd"
            minTickGap={28}
            style={{ fontSize: 10 }}
          />
          <YAxis yAxisId="left" stroke="#d62728" style={{ fontSize: 10 }} />
          <YAxis yAxisId="right" orientation="right" stroke="#1f77b4" style={{ fontSize: 10 }} />
          <Tooltip
            formatter={(v: any) => fmtNum(typeof v === 'number' ? v : null)}
            labelFormatter={(d) => d}
          />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          <Line yAxisId="left" type="monotone" dataKey="macro" name={indicator.name}
                stroke="#d62728" dot={false} strokeWidth={1.5} />
          <Line yAxisId="right" type="monotone" dataKey="market" name={marketName}
                stroke="#1f77b4" dot={false} strokeWidth={1.5} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
