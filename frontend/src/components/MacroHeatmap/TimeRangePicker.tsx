import { useApp } from '@/context/AppContext';
import { cn } from '@/lib/utils';

const OPTIONS = [
  { label: '12月', value: 12 },
  { label: '24月', value: 24 },
  { label: '36月', value: 36 },
  { label: '60月', value: 60 },
];

export default function TimeRangePicker() {
  const { timeWindow, setTimeWindow } = useApp();
  return (
    <div className="flex gap-1 items-center">
      <span className="text-xs text-gray-500">时间窗口：</span>
      {OPTIONS.map(o => (
        <button
          key={o.value}
          onClick={() => setTimeWindow(o.value)}
          className={cn(
            "px-3 py-1 text-xs rounded border",
            timeWindow === o.value
              ? "bg-blue-600 text-white border-blue-600"
              : "bg-white text-gray-600 border-gray-300 hover:bg-gray-50"
          )}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}
