
class SignalAggregator:

    def __init__(self, telegram_processor, ai_analyzer):
        self.telegram = telegram_processor
        self.ai = ai_analyzer

    def generate_signal_profile(self, token):

        velocity = self.telegram.get_velocity_score(token)

        messages = [m["text"] for m in self.telegram.mentions[token]]

        ai_result = self.ai.analyze(token, messages)

        engagement_score = min(len(messages) / 5, 10)

        authority_score = 5  # placeholder until channel weighting added

        signal_score = (
            velocity * 0.3 +
            engagement_score * 0.2 +
            ai_result["sentiment_score"] * 0.3 +
            authority_score * 0.2
        )

        return {
            "token": token,
            "velocity_score": velocity,
            "engagement_score": engagement_score,
            "authority_score": authority_score,
            "sentiment_score": ai_result["sentiment_score"],
            "narrative_strength": ai_result["narrative_strength"],
            "risk_flags": ai_result["risk_flags"],
            "signal_score": signal_score
        }