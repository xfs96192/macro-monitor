import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine, ResponsiveContainer } from 'recharts';
import type { RollingPoint } from '@/types';
import { fmtNum, fmtMonth } from '@/lib/utils';

interface Props { data: RollingPoint[]; }

export default function RollingCorrChart({ data }: Props) {
  return (
    <div className="h-[200px] bg-white border rounded p-2">
      <div className="text-xs text-gray-600 mb-1">24M 滚动相关性</div>
      <ResponsiveContainer width="100%" height="88%">
        <LineChart data={data} margin={{ top: 4, right: 20, left: 8, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
          <XAxis dataKey="date" tickFormatter={fmtMonth} minTickGap={28} style={{ fontSize: 10 }} />
          <YAxis domain={[-1, 1]} style={{ fontSize: 10 }} />
          <Tooltip formatter={(v: any) => fmtNum(typeof v === 'number' ? v : null)} />
          <ReferenceLine y={0} stroke="#999" />
          <Line type="monotone" dataKey="rho" stroke="#9333ea" strokeWidth={1.5} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
