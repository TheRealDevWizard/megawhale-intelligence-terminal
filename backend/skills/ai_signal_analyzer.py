
from openai import OpenAI
import os


class AISignalAnalyzer:

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def analyze(self, token, messages):

        prompt = f"""
You are a crypto market analyst.

Analyze the following token discussion:

Token: {token}

Messages:
{messages}

Return JSON only with:
- sentiment_score (0-10)
- narrative_strength (0-10)
- hype_score (0-10)
- structural_risk_flags (0-10)
- rug_probability_estimate (0-1)
"""

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2
        )

        content = response.choices[0].message.content

        # Expecting structured JSON
        return eval(content)  # in production use json.loads safely