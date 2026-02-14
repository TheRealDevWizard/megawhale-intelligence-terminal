import Dashboard from "./pages/Dashboard";
import ErrorBoundary from "./components/ErrorBoundary";

export default function App() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
    <div className="mx-auto max-w-7xl">
        <ErrorBoundary>
        <Dashboard />
        </ErrorBoundary>
       </div>
    </div>
  );
}
