
import asyncio
import random
from datetime import datetime, timedelta
import capital_manager
import aggression_manager
from performance_tracker import performance_tracker
from simulation_engine import SimulationEngine
from regime_engine import MarketRegimeEngine
from telegram_signal import TelegramSignalProcessor
from ai_evaluation import AIRegimeEvaluator
from trade_classifier import TradeClassifier   



class MegaWhaleAgent:

    def __init__(
        self,
        signal_layer,
        momentum_engine,
        ev_engine,
        classifier,
        simulation_engine,
        performance_tracker,
        capital_manager,
        aggression_manager
    ):
        self.signal_layer = signal_layer
        self.momentum_engine = momentum_engine
        self.ev_engine = ev_engine
        self.classifier = classifier
        self.simulation_engine = simulation_engine
        self.performance_tracker = performance_tracker
        self.capital_manager = capital_manager
        self.aggression_manager = aggression_manager

        self.watchlist = set()
        self.open_positions = {}

    # -------------------------
    # Signal Trigger Path
    # -------------------------

    async def on_signal_detected(self, token):

        print(f"Signal triggered for {token}")

        await self.evaluate_token(token)

    # -------------------------
    # Periodic Reevaluation Loop
    # -------------------------

    async def periodic_loop(self):

        while True:

            print("Running periodic reevaluation...")

            for token in list(self.watchlist):
                await self.evaluate_token(token)

            await asyncio.sleep(10)  # configurable

    # -------------------------
    # Core Evaluation Pipeline
    # -------------------------

    async def evaluate_token(self, token):

        signal_profile = self.signal_layer.generate_signal_profile(token)

        momentum_profile = self.momentum_engine.evaluate(token)

        trade_data = {
            **signal_profile,
            **momentum_profile
        }

        ev_result = self.ev_engine.evaluate(
            signal_score=trade_data["signal_score"],
            momentum_score=trade_data["momentum_score"],
            ai_confidence=trade_data.get("sentiment_score", 5),
            liquidity_score=trade_data["liquidity_score"],
            risk_penalty=trade_data.get("risk_flags", 1),
            market_health_multiplier=self.aggression_manager.market_health_score,
            capital_phase=self.capital_manager.get_capital_phase()
        )

        trade_data.update(ev_result)

        trade_class, adjusted_position = self.classifier.classify_from_dict(trade_data)

        print(f"{token} classified as {trade_class}")

        if trade_class != "CLASS_X":
            self.watchlist.add(token)

            # Simulation only
            result = self.simulation_engine.open_trade_mock(
                token,
                adjusted_position
            )

            print("Simulated result:", result)
            
        stats = performance_tracker.get_recent_stats(limit=20)

        aggression_manager.update_performance(
            win_rate=stats["win_rate"],
            consecutive_wins=stats["consecutive_wins"],
            consecutive_losses=stats["consecutive_losses"]
        )

        aggression_manager.update_drawdown(
            capital_manager.get_drawdown_percent()
        )

        aggression_manager.update_capital_phase(
           capital_manager.get_capital_phase()
        )