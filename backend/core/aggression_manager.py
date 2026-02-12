# core/aggression_manager.py

class AggressionManager:

    def __init__(self):
        self.market_health_score = 1.0   # 0.7 – 1.3
        self.recent_win_rate = 0.5       # 0–1
        self.consecutive_losses = 0
        self.consecutive_wins = 0
        self.drawdown_percent = 0.0
        self.capital_phase = "ACCELERATION"

    # -------------------------
    # External Updates
    # -------------------------

    def update_market_health(self, score):
        self.market_health_score = max(0.7, min(score, 1.3))

    def update_performance(self, win_rate, consecutive_wins, consecutive_losses):
        self.recent_win_rate = win_rate
        self.consecutive_wins = consecutive_wins
        self.consecutive_losses = consecutive_losses

    def update_drawdown(self, drawdown_percent):
        self.drawdown_percent = drawdown_percent

    def update_capital_phase(self, phase):
        self.capital_phase = phase

    # -------------------------
    # Aggression Multiplier
    # -------------------------

    def get_multiplier(self):

        base = self._phase_base_multiplier()

        performance_adj = self._performance_adjustment()
        drawdown_adj = self._drawdown_adjustment()

        multiplier = base * performance_adj * drawdown_adj * self.market_health_score

        # Clamp multiplier
        return max(0.5, min(multiplier, 1.8))

    # -------------------------
    # Internal Logic
    # -------------------------

    def _phase_base_multiplier(self):
        if self.capital_phase == "ACCELERATION":
            return 1.2
        if self.capital_phase == "COMPOUNDING":
            return 1.0
        return 0.8  # FUND_MODE more disciplined

    def _performance_adjustment(self):

        if self.consecutive_losses >= 3:
            return 0.6

        if self.consecutive_wins >= 3:
            return 1.2

        if self.recent_win_rate > 0.65:
            return 1.1

        if self.recent_win_rate < 0.4:
            return 0.8

        return 1.0

    def _drawdown_adjustment(self):

        if self.drawdown_percent > 0.20:
            return 0.5

        if self.drawdown_percent > 0.10:
            return 0.75

        return 1.0

