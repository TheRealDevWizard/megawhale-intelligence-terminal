
import sqlite3


def init_db():
    conn = sqlite3.connect("storage/trades.sqlite")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            id TEXT PRIMARY KEY,
            token TEXT,
            chain TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,

            signal_source TEXT,
            strategy_tag TEXT,
            market_regime TEXT,

            capital_phase TEXT,
            trade_class TEXT,
            manual_approved INTEGER,

            balance_at_open REAL,
            exposure_at_open REAL,

            signal_score REAL,
            momentum_score REAL,
            ai_confidence REAL,
            liquidity_score REAL,
            risk_penalty REAL,

            expected_value REAL,
            asymmetry_score REAL,
            probability_upside REAL,
            probability_downside REAL,
            risk_adjusted_confidence REAL,
            ev_grade TEXT,

            market_health REAL,
            aggression_multiplier REAL,
            proposed_position_percent REAL,

            realized_pnl_percent REAL,
            realized_pnl_amount REAL,
            outcome TEXT,
            trade_duration_seconds REAL
        )
    """)

    conn.commit()
    conn.close()