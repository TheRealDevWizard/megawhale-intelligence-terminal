# core/performance_tracker.py

import sqlite3
from statistics import mean


class PerformanceTracker:

    def __init__(self, db_path="storage/trades.sqlite"):
        self.db_path = db_path

    # -------------------------
    # Record Trade
    # -------------------------

    def record_trade(self, trade, market_health, aggression_multiplier):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO trades VALUES (
                ?, ?, ?, CURRENT_TIMESTAMP,
                ?, ?, ?,
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?,
                ?, ?, ?,
                NULL, NULL, NULL, NULL
            )
        """, (
            trade.id,
            trade.token,
            trade.chain,
            trade.capital_phase,
            trade.trade_class,
            int(trade.manual_approved),

            trade.signal_score,
            trade.momentum_score,
            trade.ai_confidence,
            trade.liquidity_score,
            trade.risk_penalty,

            trade.expected_value,
            trade.asymmetry_score,
            trade.probability_upside,
            trade.probability_downside,
            trade.risk_adjusted_confidence,
            trade.ev_grade,

            market_health,
            aggression_multiplier,
            trade.proposed_position_percent
        ))

        conn.commit()
        conn.close()

    # -------------------------
    # Close Trade
    # -------------------------

    def close_trade(self, trade_id, pnl_percent, pnl_amount, duration_seconds):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        outcome = "WIN" if pnl_percent > 0 else "LOSS"

        cursor.execute("""
            UPDATE trades
            SET realized_pnl_percent = ?,
                realized_pnl_amount = ?,
                outcome = ?,
                trade_duration_seconds = ?
            WHERE id = ?
        """, (
            pnl_percent,
            pnl_amount,
            outcome,
            duration_seconds,
            trade_id
        ))

        conn.commit()
        conn.close()

    # -------------------------
    # Performance Metrics
    # -------------------------

    def get_recent_stats(self, limit=20):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT realized_pnl_percent, outcome
            FROM trades
            WHERE outcome IS NOT NULL
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return {
                "win_rate": 0.5,
                "average_return": 0,
                "consecutive_wins": 0,
                "consecutive_losses": 0
            }

        wins = [r for r in rows if r[1] == "WIN"]
        win_rate = len(wins) / len(rows)

        avg_return = mean([r[0] for r in rows])

        # Streak calculation
        consecutive_wins = 0
        consecutive_losses = 0

        for r in rows:
            if r[1] == "WIN":
                consecutive_wins += 1
                break
            else:
                break

        for r in rows:
            if r[1] == "LOSS":
                consecutive_losses += 1
                break
            else:
                break

        return {
            "win_rate": win_rate,
            "average_return": avg_return,
            "consecutive_wins": consecutive_wins,
            "consecutive_losses": consecutive_losses
        }