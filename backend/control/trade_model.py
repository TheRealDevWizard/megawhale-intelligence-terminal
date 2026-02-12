
import uuid
from dataclasses import dataclass, field

@dataclass
class ScoredTrade:
    token: str
    chain: str
    signal_score: float
    momentum_score: float
    ai_confidence: float
    liquidity_score: float
    risk_penalty: float

    # Filled by EV Engine
    expected_value: float = 0.0
    asymmetry_score: float = 0.0
    probability_upside: float = 0.0
    probability_downside: float = 0.0
    risk_adjusted_confidence: float = 0.0
    ev_grade: str = "LOW"

    proposed_position_percent: float = 0.0

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def calculate_expected_value(self):
        # Simple EV calculation based on confidence and risk penalty
        self.probability_upside = self.ai_confidence * (1 - self.risk_penalty)
        self.probability_downside = (1 - self.ai_confidence) * self.risk_penalty
        
        # Assume a fixed upside of 100% and downside of 50% for simplicity
        upside_value = self.probability_upside * 100
        downside_value = self.probability_downside * -50
        
        self.expected_value = upside_value + downside_value
        
        # Calculate asymmetry score
        if self.probability_downside > 0:
            self.asymmetry_score = upside_value / abs(downside_value)
        else:
            self.asymmetry_score = float('inf')  # Infinite asymmetry if no downside
        
        # Risk-adjusted confidence could be a function of AI confidence and risk penalty
        self.risk_adjusted_confidence = self.ai_confidence * (1 - self.risk_penalty)
        
        # Grade the trade based on expected value
        if self.expected_value > 20:
            self.ev_grade = "HIGH"
        elif self.expected_value > 0:
            self.ev_grade = "MEDIUM"
        else:
            self.ev_grade = "LOW"
            
        def determine_position_size(self, max_risk_percent=1.0):
            # Position size could be determined by risk-adjusted confidence and a max risk threshold
            if self.risk_adjusted_confidence > 0:
                self.proposed_position_percent = min(self.risk_adjusted_confidence * max_risk_percent, max_risk_percent)
            else:
                self.proposed_position_percent = 0.0
                
        def __post_init__(self):
            self.calculate_expected_value()
            self.determine_position_size()