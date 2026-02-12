


from dataclasses import dataclass

@dataclass
class ScoredTrade:
    token: str
    chain: str
    signal_score: float
    momentum_score: float
    ai_confidence: float
    liquidity_score: float
    risk_penalty: float
    expected_value: float
    proposed_position_percent: float

class TradeClassifier:

    def __init__(self, capital_manager, aggression_manager):
        self.capital_manager = capital_manager
        self.aggression_manager = aggression_manager

    def classify(self, trade):

        if trade.expected_value <= 0:
            return "CLASS_X", 0

        if trade.risk_penalty >= 4:
            return "CLASS_X", 0

        if trade.asymmetry_score < 1.2:
            return "CLASS_X", 0

        if not self.capital_manager.can_allocate(trade.proposed_position_percent):
            return "CLASS_X", 0

        aggression_multiplier = self.aggression_manager.get_multiplier()

        adjusted_position = trade.proposed_position_percent * aggression_multiplier

        # EV-Based Escalation Logic
        if trade.ev_grade == "EXTREME" and trade.risk_adjusted_confidence >= 9:
            return "CLASS_C", adjusted_position

        if trade.ev_grade == "HIGH":
            return "CLASS_B", adjusted_position * 0.8

        if trade.ev_grade == "MODERATE":
            return "CLASS_A", adjusted_position * 0.6

        return "CLASS_X", 0