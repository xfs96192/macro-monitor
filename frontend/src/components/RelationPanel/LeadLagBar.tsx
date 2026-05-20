import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine, Cell, ResponsiveContainer } from 'recharts';
import type { LeadLagPoint } from '@/types';
import { fmtNum } from '@/lib/utils';

interface Props { data: LeadLagPoint[]; }

export default function LeadLagBar({ data }: Props) {
  if (!data || data.length === 0) {
    return <div className="h-[200px] bg-white border rounded p-2 text-xs text-gray-400">无数据</div>;
  }
  const best = data.reduce((acc, p) => Math.abs(p.rho) > Math.abs(acc.rho) ? p : acc, data[0]);

  return (
    <div className="h-[200px] bg-white border rounded p-2">
      <div className="text-xs text-gray-600 mb-1">
        Lead-Lag 互相关（lag&gt;0：宏观领先市场；最佳 lag={best.lag}，ρ={fmtNum(best.rho)}）
      </div>
      <ResponsiveContainer width="100%" height="84%">
        <BarChart data={data} margin={{ top: 4, right: 20, left: 8, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
          <XAxis dataKey="lag" style={{ fontSize: 10 }} />
          <YAxis style={{ fontSize: 10 }} />
          <Tooltip formatter={(v: any) => fmtNum(typeof v === 'number' ? v : null)} />
          <ReferenceLine y={0} stroke="#999" />
          <ReferenceLine x={0} stroke="#999" strokeDasharray="2 2" />
          <Bar dataKey="rho">
            {data.map((p, i) => (
              <Cell key={i} fill={p.lag === best.lag ? '#f59e0b' : (p.lag < 0 ? '#1f77b4' : '#d62728')} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
