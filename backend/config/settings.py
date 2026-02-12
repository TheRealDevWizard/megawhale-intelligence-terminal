

from __future__ import annotations
from typing import Tuple
import os
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv

# Load .env from repo root (megawhale/.env) by default
REPO_ROOT = Path(__file__).resolve().parents[2]  # megawhale/
ENV_PATH = REPO_ROOT / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=False)


def _env(key: str, default: Optional[str] = None) -> Optional[str]:
    return os.getenv(key, default)


def _env_bool(key: str, default: bool = False) -> bool:
    val = os.getenv(key)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "y", "on")


def _env_int(key: str, default: int) -> int:
    val = os.getenv(key)
    try:
        return int(val) if val is not None else default
    except ValueError:
        return default


def _env_float(key: str, default: float) -> float:
    val = os.getenv(key)
    try:
        return float(val) if val is not None else default
    except ValueError:
        return default


def _env_csv(key: str, default: str = "") -> List[str]:
    val = os.getenv(key, default) or ""
    return [x.strip() for x in val.split(",") if x.strip()]


@dataclass(frozen=True)
class Settings:
    """
    Central configuration for MegaWhale backend (research/intelligence mode).

    Values are loaded from .env (repo root) with safe defaults.
    """

    # Environment
    environment: str = _env("ENVIRONMENT", "development") or "development"
    debug: bool = _env_bool("DEBUG", default=True)

    # Paths
    repo_root: Path = REPO_ROOT
    storage_dir: Path = REPO_ROOT / "backend" / "storage"
    db_path: Path = REPO_ROOT / "backend" / "storage" / "trades.sqlite"
    logs_dir: Path = REPO_ROOT / "logs"

    # API Keys
    openai_api_key: Optional[str] = _env("OPENAI_API_KEY")
    telegram_token: Optional[str] = _env("TELEGRAM_TOKEN")
    bot_owner_id: Optional[int] = (
        int(_env("BOT_OWNER_ID")) if _env("BOT_OWNER_ID") and _env("BOT_OWNER_ID").isdigit() else None
    )

    # OpenAI
    openai_model: str = _env("OPENAI_MODEL", "gpt-4o-mini") or "gpt-4o-mini"
    openai_temperature: float = _env_float("OPENAI_TEMPERATURE", 0.2)
    enable_ai_overlay: bool = _env_bool("ENABLE_AI_OVERLAY", default=True)

    # Chains
    enabled_chains: Tuple[str, ...] = tuple(_env_csv("ENABLED_CHAINS", "ethereum,bsc"))

    # Orchestration loop
    periodic_eval_seconds: int = _env_int("PERIODIC_EVAL_SECONDS", 10)
    max_watchlist_tokens: int = _env_int("MAX_WATCHLIST_TOKENS", 250)

    # Momentum filters (DexScreener-style)
    min_liquidity_usd: float = _env_float("MIN_LIQUIDITY_USD", 30000.0)
    min_volume_h24_usd: float = _env_float("MIN_VOLUME_H24_USD", 20000.0)
    new_pair_max_age_minutes: int = _env_int("NEW_PAIR_MAX_AGE_MINUTES", 120)

    # Risk system thresholds
    risk_grey_threshold: float = _env_float("RISK_GREY_THRESHOLD", 7.0)
    risk_black_threshold: float = _env_float("RISK_BLACK_THRESHOLD", 9.0)
    rug_black_threshold: float = _env_float("RUG_BLACK_THRESHOLD", 0.60)

    consensus_scans_required: int = _env_int("CONSENSUS_SCANS_REQUIRED", 3)
    consensus_risk_threshold: float = _env_float("CONSENSUS_RISK_THRESHOLD", 6.0)

    # EV / classifier thresholds (you can tune later)
    ev_grade_a_min: float = _env_float("EV_GRADE_A_MIN", 0.20)
    ev_grade_b_min: float = _env_float("EV_GRADE_B_MIN", 0.10)
    ev_grade_c_min: float = _env_float("EV_GRADE_C_MIN", 0.02)

    # Dashboard API (FastAPI)
    api_host: str = _env("API_HOST", "127.0.0.1") or "127.0.0.1"
    api_port: int = _env_int("API_PORT", 8000)

    def ensure_dirs(self) -> None:
        """Create required directories (safe to call at startup)."""
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)


# singleton-ish convenience
settings = Settings()