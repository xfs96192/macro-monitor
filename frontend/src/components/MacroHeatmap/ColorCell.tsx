import type { MacroSeriesPoint, Direction } from '@/types';
import { cellColor } from '@/lib/colorScale';
import { fmtNum } from '@/lib/utils';

interface Props {
  point: MacroSeriesPoint | null;
  direction: Direction;
}

export default function ColorCell({ point, direction }: Props) {
  if (!point || point.value === null) {
    return <td className="px-1 py-1 text-center text-gray-300 bg-gray-50 text-xs">—</td>;
  }
  const { bg, fg } = cellColor(point.zscore, direction);
  return (
    <td
      className="px-1 py-1 text-center text-xs tabular-nums border-r border-white"
      style={{ background: bg, color: fg }}
      title={`${point.date}\nvalue: ${fmtNum(point.value)}\nz: ${fmtNum(point.zscore)}\npct: ${fmtNum(point.pct ? point.pct * 100 : null, 0)}%`}
    >
      {fmtNum(point.value)}
    </td>
  );
}
