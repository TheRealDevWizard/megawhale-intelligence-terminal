

from openai import OpenAI
import os


class SelfAuditEngine:

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def audit_trade(self, trade_record):

        prompt = f"""
You are auditing a crypto trade decision engine.

Trade record:
{trade_record}

Analyze:
- Was EV estimation accurate?
- Was risk penalty adequate?
- Was aggression appropriate?
- What failed?
- What should be adjusted?

Return JSON:
- ev_bias_adjustment (-1 to 1)
- risk_bias_adjustment (-1 to 1)
- aggression_bias_adjustment (-1 to 1)
- commentary
"""

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )

        return eval(response.choices[0].message.content)