from __future__ import annotations

import asyncio
import contextlib
import random
from datetime import datetime
from typing import Any, Dict, Optional, List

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
from backend.skills.dexscreener_client import DexScreenerClient
from backend.skills.momentum_engine import MomentumEngine


class AppState:
    """
    Holds long-lived singletons for the backend process.
    """

    def __init__(self) -> None:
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

        # Momentum / Dex (Option B)
        self.momentum_memory = MomentumMemory()
        self.dex = DexScreenerClient(min_interval_sec=1.2)
        self.momentum = MomentumEngine()
        self.candidates: List[Dict[str, Any]] = []

        self.last_data_pull: Dict[str, Any] = {
            "status": "idle",
            "updated_at": None,
            "notes": "No data pulled yet.",
            "counts": {"ethereum": 0, "bsc": 0, "candidates": 0},
        }

        # Live UI state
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


def dexpair_to_risk_input(p) -> Dict[str, Any]:
    """
    Map DexPair into RiskScanner's expected input.
    """
    return {
        "liquidity_usd": p.liquidity_usd,
        "volume_h24": p.volume_h24,
        "age_minutes": p.age_minutes if p.age_minutes is not None else 999999.0,
        "price_change_h1": p.price_change_h1,
        "buys_h1": 0,
        "sells_h1": 0,
        "pair_address": p.pair_address,
        "chain_id": p.chain_id,
        "url": p.url or "",
        "base_symbol": p.base_symbol,
    }


async def background_evaluation_loop(state: AppState) -> None:
    """
    Periodic research-intelligence loop (Option B live).
    - Regime: placeholder random for now
    - Dex pull: multiple queries per chain, dedupe, score
    - Risk scan: top candidates -> memory + watchlist
    """
    interval = max(1, int(settings.periodic_eval_seconds))

    while not state._stop_event.is_set():
        try:
            # -----------------------------
            # 1) Regime update (placeholder)
            # -----------------------------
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

            # -----------------------------
            # 2) Dex pull + momentum scoring
            # -----------------------------
            state.last_data_pull = {
                "status": "running",
                "updated_at": datetime.utcnow().isoformat(),
                "notes": "Pulling pairs…",
                "counts": {"ethereum": 0, "bsc": 0, "candidates": 0},
            }

            eth_queries = ["WETH", "USDT", "ETH"]
            bsc_queries = ["WBNB", "USDT", "BNB"]

            eth_pairs = []
            for q in eth_queries:
                eth_pairs += await state.dex.search_pairs(query=q, chain="ethereum")

            bsc_pairs = []
            for q in bsc_queries:
                bsc_pairs += await state.dex.search_pairs(query=q, chain="bsc")

            # Deduplicate
            seen = set()
            merged = []
            for p in (eth_pairs + bsc_pairs):
                key = (p.chain_id, p.pair_address)
                if key in seen:
                    continue
                seen.add(key)
                merged.append(p)

            candidates, momentum_stats = state.momentum.filter_and_score(merged)
            state.candidates = [c.to_dict() for c in candidates]

            # -----------------------------
            # 3) Risk scan + consensus + watchlist (top N)
            # -----------------------------
            top_n = candidates[: min(10, len(candidates))]
            for c in top_n:
                matching = next((p for p in merged if p.pair_address == c.pair_address), None)
                if not matching:
                    continue

                pair_data = dexpair_to_risk_input(matching)
                structured = state.risk_scanner.evaluate(pair_data)

                # dev-pattern multiplier
                state.dev_patterns.update(c.symbol, structured)
                mult = state.dev_patterns.pattern_risk_multiplier(structured)
                structured["composite_risk_score"] = min(float(structured["composite_risk_score"]) * mult, 10.0)

                # store in memory
                state.risk_memory.record(c.symbol, structured)

                # consensus
                consensus = state.risk_consensus.record(c.symbol, structured["composite_risk_score"])
                score = float(structured["composite_risk_score"])

                # watchlist
                if score >= settings.risk_black_threshold:
                    state.risk_watchlist.blacklist(
                        c.symbol,
                        reason=f"High risk {score:.2f} (stable={consensus.stable})",
                        rug_probability=0.0,
                    )
                elif score >= settings.risk_grey_threshold:
                    state.risk_watchlist.greylist(
                        c.symbol,
                        reason=f"Elevated risk {score:.2f} (stable={consensus.stable})",
                    )

            state.last_data_pull = {
                "status": "ok",
                "updated_at": datetime.utcnow().isoformat(),
                "notes": f"Dex pull complete. Momentum: {momentum_stats}",
                "counts": {
                    "ethereum": len(eth_pairs),
                    "bsc": len(bsc_pairs),
                    "candidates": len(state.candidates),
                },
            }

        except Exception as e:
            state.last_eval = {
                "status": "error",
                "updated_at": datetime.utcnow().isoformat(),
                "notes": repr(e),
            }
            state.last_data_pull = {
                "status": "error",
                "updated_at": datetime.utcnow().isoformat(),
                "notes": f"Data pull failed: {repr(e)}",
                "counts": {"ethereum": 0, "bsc": 0, "candidates": 0},
            }

        await asyncio.sleep(interval)


def create_app(state: Optional[AppState] = None) -> FastAPI:
    state = state or AppState()
    app = FastAPI(title="MegaWhale Backend", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.state.mw = state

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

    @app.get("/health")
    def health():
        state.last_heartbeat_at = datetime.utcnow().isoformat()
        return {"ok": True, "env": settings.environment, "debug": settings.debug, "time": state.last_heartbeat_at}

    @app.get("/api/config")
    def api_config():
        return {
            "environment": settings.environment,
            "enabled_chains": list(settings.enabled_chains),
            "min_liquidity_usd": settings.min_liquidity_usd,
            "min_volume_h24_usd": settings.min_volume_h24_usd,
            "new_pair_max_age_minutes": settings.new_pair_max_age_minutes,
            "risk_grey_threshold": settings.risk_grey_threshold,
            "risk_black_threshold": settings.risk_black_threshold,
            "rug_black_threshold": settings.rug_black_threshold,
            "consensus_scans_required": settings.consensus_scans_required,
            "consensus_risk_threshold": settings.consensus_risk_threshold,
            "periodic_eval_seconds": settings.periodic_eval_seconds,
            "enable_ai_overlay": settings.enable_ai_overlay,
        }

    @app.get("/api/dashboard")
    def api_dashboard():
        watch = state.risk_watchlist.snapshot()
        black = sum(1 for v in watch.values() if v.get("list_type") == "black")
        grey = sum(1 for v in watch.values() if v.get("list_type") == "grey")
        rug = sum(1 for v in watch.values() if v.get("list_type") == "rug")

        return {
            "regime": state.last_regime,
            "risk": {
                "watchlist": watch,
                "risk_memory_counts": state.risk_memory.snapshot(),
                "dev_pattern_stats": state.dev_patterns.snapshot(),
            },
            "summary": {"blacklist_count": black, "greylist_count": grey, "ruglist_count": rug},
            "candidates": state.candidates,
            "meta": {
                "heartbeat": state.last_heartbeat_at,
                "last_eval": state.last_eval,
                "last_data_pull": state.last_data_pull,
            },
        }

    @app.websocket("/ws/live")
    async def ws_live(websocket: WebSocket):
        await websocket.accept()
        try:
            while True:
                payload = {
                    "type": "live_state",
                    "time": datetime.utcnow().isoformat(),
                    "regime": state.last_regime,
                    "candidates": state.candidates[:20],
                    "risk": {
                        "watchlist": state.risk_watchlist.snapshot(),
                        "risk_memory_counts": state.risk_memory.snapshot(),
                    },
                    "meta": {
                        "last_eval": state.last_eval,
                        "last_data_pull": state.last_data_pull,
                    },
                }
                await websocket.send_json(payload)
                await asyncio.sleep(2)
        except WebSocketDisconnect:
            return

    return app


app = create_app()