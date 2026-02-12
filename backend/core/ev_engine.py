
import math


class ExpectedValueEngine:

    def __init__(self):
        pass

    # -------------------------
    # Public Interface
    # -------------------------

    def evaluate(
        self,
        signal_score,
        momentum_score,
        ai_confidence,
        liquidity_score,
        risk_penalty,
        market_health_multiplier=1.0,
        capital_phase="ACCELERATION"
    ):
        """
        Returns structured EV analysis
        """

        probability_up = self._estimate_upside_probability(
            signal_score,
            momentum_score,
            ai_confidence,
            liquidity_score
        )

        probability_down = self._estimate_downside_probability(
            risk_penalty,
            liquidity_score,
            ai_confidence
        )

        upside_multiple = self._estimate_upside_multiple(
            momentum_score,
            ai_confidence,
            capital_phase
        )

        downside_multiple = self._estimate_downside_multiple(risk_penalty)

        expected_value = (
            (probability_up * upside_multiple)
            - (probability_down * downside_multiple)
        )

        expected_value *= market_health_multiplier

        asymmetry_score = self._calculate_asymmetry(
            upside_multiple,
            downside_multiple
        )

        risk_adjusted_confidence = self._risk_adjust_confidence(
            ai_confidence,
            risk_penalty,
            liquidity_score
        )

        ev_grade = self._grade_ev(expected_value)

        return {
            "expected_value": expected_value,
            "asymmetry_score": asymmetry_score,
            "probability_upside": probability_up,
            "probability_downside": probability_down,
            "risk_adjusted_confidence": risk_adjusted_confidence,
            "ev_grade": ev_grade
        }

    # -------------------------
    # Probability Modeling
    # -------------------------

    def _estimate_upside_probability(
        self,
        signal,
        momentum,
        confidence,
        liquidity
    ):

        base = (
            (signal * 0.25) +
            (momentum * 0.35) +
            (confidence * 0.30) +
            (liquidity * 0.10)
        )

        # Convert 0–10 scale into probability
        probability = base / 12  # normalizing factor

        return min(max(probability, 0.05), 0.85)

    def _estimate_downside_probability(
        self,
        risk_penalty,
        liquidity,
        confidence
    ):

        risk_factor = (risk_penalty * 0.5) - (liquidity * 0.1)

        confidence_buffer = (10 - confidence) * 0.05

        probability = 0.15 + risk_factor + confidence_buffer

        return min(max(probability, 0.05), 0.80)

    # -------------------------
    # Return Modeling
    # -------------------------

    def _estimate_upside_multiple(
        self,
        momentum,
        confidence,
        capital_phase
    ):

        base = 1 + (momentum / 10) + (confidence / 20)

        if capital_phase == "ACCELERATION":
            base *= 1.2

        if capital_phase == "FUND_MODE":
            base *= 0.85

        return min(base, 4.0)

    def _estimate_downside_multiple(self, risk_penalty):

        return 1 + (risk_penalty * 0.5)

    # -------------------------
    # Advanced Metrics
    # -------------------------

    def _calculate_asymmetry(self, upside, downside):

        if downside == 0:
            return 0

        return upside / downside

    def _risk_adjust_confidence(
        self,
        confidence,
        risk_penalty,
        liquidity
    ):

        adjusted = confidence - (risk_penalty * 0.8) + (liquidity * 0.3)

        return min(max(adjusted, 0), 10)

    def _grade_ev(self, ev):

        if ev <= 0:
            return "LOW"

        if ev < 0.5:
            return "MODERATE"

        if ev < 1.2:
            return "HIGH"

        return "EXTREME"