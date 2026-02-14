import React from "react";

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { err: null };
  }

  static getDerivedStateFromError(err) {
    return { err };
  }

  componentDidCatch(err, info) {
    console.error("UI crashed:", err, info);
  }

  render() {
    if (this.state.err) {
      return (
        <div className="min-h-screen bg-black text-white p-6">
          <h1 className="text-2xl font-bold text-rose-300">MegaWhale UI crashed</h1>
          <pre className="mt-4 whitespace-pre-wrap text-sm text-white/80">
            {String(this.state.err?.stack || this.state.err)}
          </pre>
        </div>
      );
    }
    return this.props.children;
  }
}
