# backend/app.py

from __future__ import annotations

import asyncio
import contextlib
import random
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.config.settings import settings

# Core / Skills
from backend.core.risk_controller import RiskController
from backend.skills.risk_scanner import RiskScanner
from backend.skills.risk_memory import RiskMemory
from backend.skills.risk_watchlist import RiskWatchlist
from backend.skills.dev_pattern_engine import DeveloperPatternEngine
from backend.skills.risk_consensus_engine import RiskConsensusEngine
from backend.skills.momentum_memory import MomentumMemory


class AppState:
    """
    Holds long-lived singletons for the backend process.
    This avoids circular imports and supports dependency injection cleanly.
    """

    def __init__(self) -> None:
        # Ensure dirs early
        settings.ensure_dirs()

        # Risk stack
        self.risk_scanner = RiskScanner()
        self.risk_memory = RiskMemory()
        self.risk_watchlist = RiskWatchlist(
            grey_risk_threshold=settings.risk_grey_threshold,
            black_risk_threshold=settings.risk_black_threshold,
            black_rug_threshold=settings.rug_black_threshold,
        )
        self.dev_patterns = DeveloperPatternEngine()
        self.risk_consensus = RiskConsensusEngine(
            scans_required=settings.consensus_scans_required,
            threshold=settings.consensus_risk_threshold,
        )

        self.risk_controller = RiskController(
            scanner=self.risk_scanner,
            memory=self.risk_memory,
            watchlist=self.risk_watchlist,
            dev_patterns=self.dev_patterns,
            consensus=self.risk_consensus,
            enable_ai_overlay=settings.enable_ai_overlay,
        )

        # Momentum memory (momentum engine will use this)
        self.momentum_memory = MomentumMemory()

        # Placeholder live state for UI
        self.last_regime: Dict[str, Any] = {
            "regime": "UNKNOWN",
            "regime_score": 0,
            "risk_multiplier": 1.0,
            "aggression_bias": 1.0,
            "updated_at": None,
        }

        self.last_eval: Dict[str, Any] = {
            "status": "idle",
            "updated_at": None,
            "notes": "Background loop not started yet.",
        }

        self.last_heartbeat_at: str = datetime.utcnow().isoformat()

        # Background task controls
        self._bg_task: Optional[asyncio.Task] = None
        self._stop_event = asyncio.Event()


async def background_evaluation_loop(state: AppState) -> None:
    """
    Periodic research-intelligence loop.
    Later we will plug in:
      - market data fetch
      - regime engine
      - momentum engine
      - risk controller on candidates
      - telemetry storage
      - websocket push/broadcast

    For now: updates last_eval + last_regime to prove the loop is alive.
    """
    interval = max(1, int(settings.periodic_eval_seconds))

    while not state._stop_event.is_set():
        try:
            # Placeholder regime logic (replace with MarketRegimeEngine later)
            regime_score = random.randint(-100, 100)

            if regime_score > 30:
                regime = "BULL"
                risk_mult = 1.15
                aggr = 1.10
            elif regime_score < -30:
                regime = "BEAR"
                risk_mult = 0.85
                aggr = 0.80
            else:
                regime = "CHOP"
                risk_mult = 1.0
                aggr = 0.95

            now = datetime.utcnow().isoformat()

            state.last_regime = {
                "regime": regime,
                "regime_score": regime_score,
                "risk_multiplier": risk_mult,
                "aggression_bias": aggr,
                "updated_at": now,
            }

            state.last_eval = {
                "status": "ok",
                "updated_at": now,
                "notes": f"Loop ticked. Next in {interval}s.",
            }

        except Exception as e:
            state.last_eval = {
                "status": "error",
                "updated_at": datetime.utcnow().isoformat(),
                "notes": str(e),
            }

        await asyncio.sleep(interval)


def create_app(state: Optional[AppState] = None) -> FastAPI:
    state = state or AppState()

    app = FastAPI(title="MegaWhale Backend", version="0.1.0")

    # CORS for React (dev)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Attach state
    app.state.mw = state

    # -------------------------
    # Lifecycle
    # -------------------------

    @app.on_event("startup")
    async def _startup():
        state._stop_event.clear()
        state._bg_task = asyncio.create_task(background_evaluation_loop(state))
        state.last_eval = {
            "status": "starting",
            "updated_at": datetime.utcnow().isoformat(),
            "notes": "Background loop started.",
        }

    @app.on_event("shutdown")
    async def _shutdown():
        state._stop_event.set()
        if state._bg_task:
            state._bg_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await state._bg_task
            state._bg_task = None

    # -------------------------
    # Health & Info
    # -------------------------

    @app.get("/health")
    def health():
        state.last_heartbeat_at = datetime.utcnow().isoformat()
        return {
            "ok": True,
            "env": settings.environment,
            "debug": settings.debug,
            "time": state.last_heartbeat_at,
        }

    @app.get("/api/config")
    def api_config():
        """
        Returns safe config fields (never secrets).
        Useful for frontend to display thresholds.
        """
        return {
            "environment": settings.environment,
            "enabled_chains": list(settings.enabled_chains),
            "min_liquidity_usd": settings.min_liquidity_usd,
            "min_volume_h24_usd": settings.min_volume_h24_usd,
            "risk_grey_threshold": settings.risk_grey_threshold,
            "risk_black_threshold": settings.risk_black_threshold,
            "rug_black_threshold": settings.rug_black_threshold,
            "consensus_scans_required": settings.consensus_scans_required,
            "consensus_risk_threshold": settings.consensus_risk_threshold,
            "periodic_eval_seconds": settings.periodic_eval_seconds,
            "enable_ai_overlay": settings.enable_ai_overlay,
        }

    # -------------------------
    # Dashboard API (minimal v1)
    # -------------------------

    @app.get("/api/dashboard")
    def api_dashboard():
        
        watch = state.risk_watchlist.snapshot()
        
        black = sum(1 for v in watch.values() if v.get("list_type") == "black")
        grey = sum(1 for v in watch.values() if v.get("list_type") == "grey")
        rug = sum(1 for v in watch.values() if v.get("list_type") == "rug")

        
        return {
            "regime": state.last_regime,
            "risk": {
                "watchlist": state.risk_watchlist.snapshot(),
                "risk_memory_counts": state.risk_memory.snapshot(),
                "dev_pattern_stats": state.dev_patterns.snapshot(),
            },
            "Summary": {
                "blacklist_count": black,
                "greylist_count": grey,
                "ruglist_count": rug,
            },
            
            "meta": {
                "heartbeat": state.last_heartbeat_at,
                "last_eval": state.last_eval,
        
            
            },
        }

    # -------------------------
    # WebSocket (live feed stub)
    # -------------------------

    @app.websocket("/ws/live")
    async def ws_live(websocket: WebSocket):
        await websocket.accept()
        try:
            while True:
                payload = {
                    "type": "live_state",
                    "time": datetime.utcnow().isoformat(),
                    "regime": state.last_regime,
                    "risk": {
                        "watchlist": state.risk_watchlist.snapshot(),
                        "risk_memory_counts": state.risk_memory.snapshot(),
                    },
                    "meta": {
                        "last_eval": state.last_eval,
                    },
                }
                await websocket.send_json(payload)
                await asyncio.sleep(2)
        except WebSocketDisconnect:
            return

    return app


# ✅ module-level variable so imports + uvicorn work:
# uvicorn backend.app:app --reload
app = create_app()