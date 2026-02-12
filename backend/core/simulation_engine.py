

import random
import time


class SimulationEngine:

    def __init__(self, capital_manager, performance_tracker):
        self.capital_manager = capital_manager
        self.performance_tracker = performance_tracker

    def open_trade(self, trade, stop_loss=0.15, take_profit=0.30):
        """
        Simulate a trade lifecycle.
        """

        entry_price = 1.0  # normalized baseline
        current_price = entry_price
        start_time = time.time()

        volatility = random.uniform(0.01, 0.05)
        momentum_bias = trade.momentum_score / 10

        while True:

            # Simulated price movement
            drift = (momentum_bias - 0.5) * volatility
            noise = random.uniform(-volatility, volatility)

            current_price += drift + noise

            change_percent = (current_price - entry_price)

            # Stop Loss
            if change_percent <= -stop_loss:
                return self._close_trade(trade, change_percent, start_time)

            # Take Profit
            if change_percent >= take_profit:
                return self._close_trade(trade, change_percent, start_time)

            # Safety timeout
            if time.time() - start_time > 10:
                return self._close_trade(trade, change_percent, start_time)

    def _close_trade(self, trade, pnl_percent, start_time):

        duration = time.time() - start_time

        pnl_amount = self.capital_manager.balance * pnl_percent

        self.capital_manager.update_balance(pnl_amount)

        self.performance_tracker.close_trade(
            trade_id=trade.id,
            pnl_percent=pnl_percent,
            pnl_amount=pnl_amount,
            duration_seconds=duration
        )

        return {
            "pnl_percent": pnl_percent,
            "pnl_amount": pnl_amount,
            "duration": duration
        }