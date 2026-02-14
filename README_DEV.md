<p align="center">
  <img src="https://img.shields.io/badge/AI-Powered-purple?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Market-Intelligence-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Risk-Research-red?style=for-the-badge" />
  <img src="https://img.shields.io/badge/React-Dashboard-61DAFB?style=for-the-badge&logo=react&logoColor=black" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
</p>

🐋 MegaWhale Intelligence Terminal

Elite AI-Powered Crypto Market Intelligence & Risk Research Framework
Built for structured analysis, adaptive modeling, and manual decision support.

🚀 Overview

MegaWhale Intelligence Terminal is an institutional-grade AI-powered crypto market research and decision-support system.

It combines:

AI-driven social signal analysis

On-chain momentum modeling

Multi-layer risk detection

Expected value (EV) probability modeling

Adaptive aggression scaling

Macro market regime classification

Self-auditing intelligence

Simulation-based research testing

React-based real-time intelligence dashboard

⚠️ This system does not execute trades automatically.
It produces structured intelligence for manual decision-making.

🧠 Core Capabilities
📡 Signal Intelligence

Telegram & Twitter ingestion

Token mention extraction

Velocity scoring

Engagement scoring

Authority weighting

AI narrative analysis (OpenAI)

📊 On-Chain Momentum Engine

Liquidity scoring

Liquidity growth delta tracking

Volume spike detection

Buy/Sell imbalance modeling

Age-based asymmetry modeling

Pair memory tracking

🛡 Advanced Risk Scanner

Liquidity stability analysis

Volume integrity detection

Transaction imbalance modeling

Volatility anomaly detection

Honeypot probability modeling

Rug probability estimation

Risk memory engine

Dynamic blacklist & greylist

Multi-scan consensus validation

Developer behavioral fingerprint detection

Concentration risk proxy modeling

Liquidity unlock anomaly detection

📈 Expected Value (EV) Engine

Upside probability modeling

Downside probability estimation

Asymmetry calculation

Risk-adjusted confidence scoring

EV grading system

🌎 Market Regime Engine

Hybrid structured + AI macro analysis:

BTC/ETH trend modeling

Volatility proxy detection

Dominance shifts

AI regime classification

Risk multiplier output

Aggression bias output

💰 Capital & Aggression Management

Capital phase detection (Acceleration → Compounding → Fund Mode)

Drawdown tracking

Performance bias adjustment

Risk-aware aggression dampening

Regime-aware scaling

🔁 Hybrid Orchestration Engine

Signal-triggered evaluation

Periodic reevaluation loop

Watchlist tracking

Stability filtering

🧪 Simulation Engine

Paper-trade lifecycle modeling

TP / SL simulation

PnL tracking

Balance updates

Research-mode validation

📊 Performance Telemetry

Stored per trade:

Signal metrics

Momentum metrics

Risk metrics

EV metrics

Regime state

Aggression multiplier

Capital phase

Outcome & duration

Supports:

Win rate by EV bucket

Win rate by risk bucket

Win rate by regime

Chain segmentation

Strategy segmentation

🧠 AI Self-Audit Engine

After each closed trade:

Evaluates EV bias

Evaluates risk under/overestimation

Evaluates aggression miscalibration

Produces structured adjustment recommendations

Applies bounded parameter drift

🖥 React Intelligence Dashboard

Real-time macro regime panel

Aggression multiplier display

Risk heatmap

Watchlist intelligence table

Performance charts

AI self-audit feed

Portfolio allocation modeling

Trade replay viewer

WebSocket live feed

🏗 Project Structure

megawhale/
├── backend/
│   ├── agents/
│   │   ├── __init__.py
│   │   └── orchestrator.py
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   │
│   ├── control/
│   │   ├── __init__.py
│   │   ├── cli_interface.py
│   │   ├── confirmation_router.py
│   │   ├── telegram_interface.py
│   │   ├── trade_classifier.py
│   │   └── trade_model.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── aggression_manager.py
│   │   ├── capital_manager.py
│   │   ├── ev_engine.py
│   │   ├── performance_tracker.py
│   │   ├── regime_engine.py
│   │   ├── risk_controller.py
│   │   ├── self_audit_engine.py
│   │   └── simulation_engine.py
│   │
│   ├── skills/
│   │   ├── __init__.py
│   │   ├── ai_signal_analyzer.py
│   │   ├── dev_pattern_engine.py
│   │   ├── dexscreener_client.py
│   │   ├── momentum_engine.py
│   │   ├── momentum_memory.py
│   │   ├── risk_consensus_engine.py
│   │   ├── risk_memory.py
│   │   ├── risk_scanner.py
│   │   ├── risk_watchlist.py
│   │   ├── signal_aggregator.py
│   │   ├── telegram_signal.py
│   │   └── twitter_signal.py
│   │
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── db.py
│   │   └── trades.sqlite
│   │
│   └── dashboard_app.py
│
├── megawhale-ui/
│   ├── src/
│   │   ├── assets/
│   │   │   └── react.svg
│   │   ├── components/
│   │   │   ├── AggressionPanel.jsx
│   │   │   ├── CandidatesTable.jsx
│   │   │   ├── PerformancePanel.jsx
│   │   │   ├── PortfolioPanel.jsx
│   │   │   ├── RegimePanel.jsx
│   │   │   ├── SelfAuditPanel.jsx
│   │   │   └── WatchlistTable.jsx
│   │   ├── hooks/
│   │   │   └── useWebSocket.js
│   │   ├── lib/
│   │   │   ├── api.js
│   │   │   └── ws.js
│   │   ├── pages/
│   │   │   └── Dashboard.jsx
│   │   ├── store/
│   │   │   └── useStore.js
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
│
├── Makefile
├── README.md
├── README_DEV.md
├── ROADMAP.md
└── .env

🛠 Installation
Backend
pip install -r requirements.txt
uvicorn backend.dashboard_app:app --reload
Frontend
cd megawhale-ui
npm install
npm run dev
🔐 Environment Variables

Create .env:

OPENAI_API_KEY=your_key_here
TELEGRAM_TOKEN=optional
BOT_OWNER_ID=optional
🧭 Development Roadmap

Planned upgrades:

WebSocket streaming refinement

Scenario stress testing engine

Portfolio-level allocation simulator

Dockerized full-stack deployment

Cloud-ready multi-instance scaling

Advanced anomaly detection modules

Reinforcement-style adaptive modeling lab

🧠 Philosophy

MegaWhale is designed as:

A research intelligence framework

A decision-support system

A risk-aware adaptive engine

It emphasizes:

Structured analysis

Controlled parameter drift

Risk mitigation

Manual execution discipline

Institutional-grade modeling