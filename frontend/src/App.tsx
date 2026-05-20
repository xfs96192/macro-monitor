import { AppProvider, useApp } from '@/context/AppContext';
import MacroHeatmap from '@/components/MacroHeatmap';
import RelationPanel from '@/components/RelationPanel';
import { cn } from '@/lib/utils';

function TabButton({ value, label }: { value: 'heatmap' | 'relation'; label: string }) {
  const { activeTab, setActiveTab } = useApp();
  return (
    <button
      onClick={() => setActiveTab(value)}
      className={cn(
        "px-4 py-2 text-sm font-medium border-b-2 transition-colors",
        activeTab === value
          ? "border-blue-600 text-blue-600"
          : "border-transparent text-gray-500 hover:text-gray-700"
      )}
    >
      {label}
    </button>
  );
}

function Shell() {
  const { activeTab } = useApp();
  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b bg-white px-6 py-3 flex items-center justify-between">
        <h1 className="text-lg font-semibold">宏观监测系统</h1>
        <nav className="flex gap-2">
          <TabButton value="heatmap" label="宏观热力图" />
          <TabButton value="relation" label="关系分析" />
        </nav>
      </header>
      <main className="flex-1 overflow-auto p-4">
        {activeTab === 'heatmap' ? <MacroHeatmap /> : <RelationPanel />}
      </main>
    </div>
  );
}

export default function App() {
  return (
    <AppProvider>
      <Shell />
    </AppProvider>
  );
}
