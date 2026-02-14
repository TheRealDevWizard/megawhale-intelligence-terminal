from __future__ import annotations

from typing import Any, Dict


class RiskScanner:
    """
    Structured heuristic risk evaluation.
    Returns a dict with component risk scores and composite score.
    """

    def evaluate(self, pair_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        pair_data should be a dict (DexScreener-style snapshot).
        This function must NEVER throw.
        """

        # ---- Extract fields safely ----
        liquidity_usd = float(pair_data.get("liquidity_usd", 0))
        volume_h24 = float(pair_data.get("volume_h24", 0))
        age_minutes = float(pair_data.get("age_minutes", 0))
        price_change_h1 = float(pair_data.get("price_change_h1", 0))
        buys_h1 = int(pair_data.get("buys_h1", 0))
        sells_h1 = int(pair_data.get("sells_h1", 0))

        # ---- Age Risk ----
        if age_minutes <= 30:
            age_risk = 8
        elif age_minutes <= 120:
            age_risk = 6
        elif age_minutes > 1440:
            age_risk = 2
        else:
            age_risk = 4

        # ---- Liquidity Risk ----
        if liquidity_usd < 10000:
            liquidity_risk = 9
        elif liquidity_usd < 30000:
            liquidity_risk = 7
        elif liquidity_usd < 100000:
            liquidity_risk = 4
        else:
            liquidity_risk = 2

        # ---- Volatility Risk ----
        volatility_risk = min(abs(price_change_h1) / 20.0, 10.0)

        # ---- Transaction Imbalance Risk ----
        total_tx = buys_h1 + sells_h1
        if total_tx == 0:
            txn_risk = 5
        else:
            imbalance = abs(buys_h1 - sells_h1) / total_tx
            txn_risk = min(imbalance * 10.0, 10.0)

        # ---- Composite Score ----
        composite = (
            age_risk * 0.25 +
            liquidity_risk * 0.30 +
            volatility_risk * 0.20 +
            txn_risk * 0.25
        )

        composite = max(0.0, min(composite, 10.0))

        return {
            "age_risk": age_risk,
            "liquidity_risk": liquidity_risk,
            "volatility_risk": volatility_risk,
            "txn_risk": txn_risk,
            "composite_risk_score": composite,
        }

    # Optional AI overlay stub
    def ai_risk_overlay(self, structured_risk: Dict[str, Any], pair_data: Dict[str, Any], signal_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Stub for AI-based enhancement.
        Safe default that mirrors structured risk.
        """

        score = structured_risk.get("composite_risk_score", 5.0)

        return {
            "overall_risk_score": score,
            "rug_probability": min(score / 10.0, 1.0),
            "honeypot_probability": min(score / 12.0, 1.0),
            "confidence": 0.5,
        }
    
    
    def pattern_risk_multiplier(self, structured_risk: Dict[str, Any]) -> float:
        """
        Placeholder for developer pattern risk multiplier.
        In a real implementation, this would analyze the structured risk and return a multiplier.
        For now, it returns 1.0 (no change).
        """
        return 1.0
    
    
