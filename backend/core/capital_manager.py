

from config import settings


class CapitalManager:

    def __init__(self, initial_balance=100.0):
        self.simulation_mode = settings.SIMULATION_MODE

        # Balance tracking
        self.balance = initial_balance
        self.peak_balance = initial_balance

        # Exposure
        self.current_exposure = 0.0

        # Risk limits
        self.max_portfolio_exposure = 0.35
        self.capital_floor = 70.0
        self.daily_loss_limit = 0.20  # 20%

    # -------------------------
    # Balance & Drawdown Logic
    # -------------------------

    def update_balance(self, pnl):
        self.balance += pnl

        if self.balance > self.peak_balance:
            self.peak_balance = self.balance

    def get_drawdown_percent(self):
        if self.peak_balance == 0:
            return 0
        return (self.peak_balance - self.balance) / self.peak_balance

    def is_below_floor(self):
        return self.balance <= self.capital_floor

    # -------------------------
    # Exposure Management
    # -------------------------

    def can_allocate(self, position_percent):
        return (self.current_exposure + position_percent) <= self.max_portfolio_exposure

    def allocate(self, position_percent):
        self.current_exposure += position_percent

    def release(self, position_percent):
        self.current_exposure -= position_percent
        if self.current_exposure < 0:
            self.current_exposure = 0

    # -------------------------
    # Risk Per Trade Logic
    # -------------------------

    def calculate_position_size(self, stop_loss_percent, risk_percent):
        """
        risk_percent = how much of total balance you are willing to risk
        stop_loss_percent = distance to stop
        """

        risk_amount = self.balance * risk_percent
        position_size = risk_amount / stop_loss_percent

        return min(position_size, self.balance)

    # -------------------------
    # Capital Phase Detection
    # -------------------------

    def get_capital_phase(self):

        if self.balance < 500:
            return "ACCELERATION"

        if self.balance < 2500:
            return "COMPOUNDING"

        return "FUND_MODE"

    # -------------------------
    # Dynamic Baseline Risk
    # -------------------------

    def get_base_risk_percent(self):

        phase = self.get_capital_phase()

        if phase == "ACCELERATION":
            return 0.10  # 10% risk

        if phase == "COMPOUNDING":
            return 0.05  # 5%

        return 0.02  # 2% in fund mode