
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from backend.skills.risk_scanner import RiskScanner
from backend.skills.risk_memory import RiskMemory
from backend.skills.risk_watchlist import RiskWatchlist
from backend.skills.dev_pattern_engine import DeveloperPatternEngine
from backend.skills.risk_consensus_engine import RiskConsensusEngine, ConsensusResult


@dataclass
class RiskAssessment:
    token: str
    chain: str

    # Core scores
    composite_risk_score: float  # 0-10
    rug_probability: float       # 0-1
    honeypot_probability: float  # 0-1

    # Flags
    blacklisted: bool
    greylisted: bool
    consensus_stable: bool

    # Debug detail payloads (useful for dashboard + telemetry)
    structured: Dict[str, Any]
    ai_overlay: Optional[Dict[str, Any]]
    consensus: ConsensusResult
    notes: str = ""


class RiskController:
    """
    High-level risk orchestrator.

    Takes pair/token market data (e.g. DexScreener pair JSON) and produces:
    - Structured risk score (heuristics)
    - Optional AI overlay risk judgment (if enabled)
    - Memory + watchlist updates
    - Developer-pattern multiplier adjustment
    - Multi-scan consensus gating result
    """

    def __init__(
        self,
        *,
        scanner: Optional[RiskScanner] = None,
        memory: Optional[RiskMemory] = None,
        watchlist: Optional[RiskWatchlist] = None,
        dev_patterns: Optional[DeveloperPatternEngine] = None,
        consensus: Optional[RiskConsensusEngine] = None,
        enable_ai_overlay: bool = True,
    ):
        self.scanner = scanner or RiskScanner()
        self.memory = memory or RiskMemory()
        self.watchlist = watchlist or RiskWatchlist()
        self.dev_patterns = dev_patterns or DeveloperPatternEngine()
        self.consensus = consensus or RiskConsensusEngine(scans_required=3, threshold=6.0)

        self.enable_ai_overlay = enable_ai_overlay

    def assess(
        self,
        *,
        token: str,
        chain: str,
        pair_data: Dict[str, Any],
        signal_context: Optional[Dict[str, Any]] = None,
    ) -> RiskAssessment:
        """
        pair_data: A single pair JSON object (DexScreener-style) or equivalent snapshot.
        signal_context: Optional extra context from signal layer (source, narrative, etc.)
        """

        # 1) Structured risk
        structured = self.scanner.evaluate(pair_data)
        self.dev_patterns.update(token, structured)

        # 2) Optional AI overlay (kept optional and bounded)
        ai_overlay = None
        if self.enable_ai_overlay and hasattr(self.scanner, "ai_risk_overlay"):
            try:
                ai_overlay = self.scanner.ai_risk_overlay(
                    structured_risk=structured,
                    pair_data=pair_data,
                    signal_context=signal_context or {},
                )
            except Exception as e:
                # Never let AI failures break pipeline
                ai_overlay = {"error": str(e)}

        # 3) Compose final score (bounded 0..10)
        structured_score = float(structured.get("composite_risk_score", 5.0))

        ai_score = None
        rug_prob = 0.25
        honey_prob = 0.20

        if ai_overlay and "overall_risk_score" in ai_overlay:
            ai_score = float(ai_overlay.get("overall_risk_score", structured_score))
            rug_prob = float(ai_overlay.get("rug_probability", rug_prob))
            honey_prob = float(ai_overlay.get("honeypot_probability", honey_prob))

        # Default blend: more weight to structured (safer / deterministic)
        blended = structured_score
        if ai_score is not None:
            blended = (structured_score * 0.65) + (ai_score * 0.35)

        # 4) Developer-pattern multiplier (behavioral fingerprinting)
        pattern_mult = self.dev_patterns.pattern_risk_multiplier(structured)
        blended *= pattern_mult

        # Clamp
        blended = max(0.0, min(blended, 10.0))

        # 5) Update memory
        self.memory.update(token, {**structured, "composite_risk_score": blended})

        # 6) Update watchlists based on blended + probabilities
        self.watchlist.update_lists(token, risk_score=blended, rug_probability=rug_prob)

        blacklisted = self.watchlist.is_blacklisted(token)
        greylisted = self.watchlist.is_greylisted(token)

        # 7) Multi-scan consensus gate
        consensus_result = self.consensus.record(token, blended)
        consensus_stable = consensus_result.stable

        notes = ""
        if blacklisted:
            notes = "Token blacklisted due to high rug probability."
        elif not consensus_stable:
            notes = f"Consensus not stable yet: need {consensus_result.scans_required} scans < {consensus_result.threshold}."

        return RiskAssessment(
            token=token,
            chain=chain,
            composite_risk_score=blended,
            rug_probability=max(0.0, min(rug_prob, 1.0)),
            honeypot_probability=max(0.0, min(honey_prob, 1.0)),
            blacklisted=blacklisted,
            greylisted=greylisted,
            consensus_stable=consensus_stable,
            structured=structured,
            ai_overlay=ai_overlay,
            consensus=consensus_result,
            notes=notes,
        )