# control/cli_interface.py

import asyncio
from config import settings

async def cli_confirmation(trade):
    print("\n⚠ CLI Confirmation Required ⚠")
    print(f"Token: {trade.token}")
    print(f"Confidence: {trade.confidence}")
    print(f"Position: {trade.position_percent}%")

    loop = asyncio.get_event_loop()

    try:
        decision = await asyncio.wait_for(
            loop.run_in_executor(None, input, "Type YES to approve: "),
            timeout=settings.CLI_TIMEOUT
        )
        return decision.strip().lower() == "yes"
    except asyncio.TimeoutError:
        print("CLI timeout.")
        return False