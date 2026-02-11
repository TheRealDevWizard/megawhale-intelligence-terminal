
import RegimePanel from "../components/RegimePanel";
import AggressionPanel from "../components/AggressionPanel";
import WatchlistTable from "../components/WatchlistTable";
import PerformancePanel from "../components/PerformancePanel";
import SelfAuditPanel from "../components/SelfAuditPanel";
import PortfolioPanel from "../components/PortfolioPanel";

export default function Dashboard() {
  return (
    <div className="min-h-screen text-gray-200 p-6">
      <h1 className="text-3xl font-bold text-purple-400 mb-6">
        🐋 MegaWhale Intelligence Terminal
      </h1>

      <div className="grid grid-cols-3 gap-6 mb-6">
        <RegimePanel />
        <AggressionPanel />
        <PortfolioPanel />
      </div>

      <div className="mb-6">
        <WatchlistTable />
      </div>

      <div className="grid grid-cols-2 gap-6 mb-6">
        <PerformancePanel />
        <SelfAuditPanel />
      </div>
    </div>
  );
}