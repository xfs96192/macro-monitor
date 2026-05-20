import type { MacroIndicator } from '@/types';
import ColorCell from './ColorCell';
import { useApp } from '@/context/AppContext';

interface Props {
  indicator: MacroIndicator;
  dateColumns: string[];
}

export default function IndicatorRow({ indicator, dateColumns }: Props) {
  const { setSelectedIndicator, setActiveTab } = useApp();
  const map = new Map(indicator.series.map(p => [p.date, p]));

  const handleClick = () => {
    setSelectedIndicator(indicator.id);
    setActiveTab('relation');
  };

  return (
    <tr className="hover:bg-blue-50/50">
      <td
        onClick={handleClick}
        className="sticky left-0 z-10 bg-white border-r px-2 py-1 text-xs whitespace-nowrap cursor-pointer hover:text-blue-600 hover:underline"
      >
        {indicator.name}
      </td>
      {dateColumns.map(d => (
        <ColorCell
          key={d}
          point={map.get(d) ?? null}
          direction={indicator.direction}
        />
      ))}
    </tr>
  );
}
