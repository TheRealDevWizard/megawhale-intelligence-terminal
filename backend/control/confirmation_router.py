

from control.cli_interface import cli_confirmation

class ConfirmationRouter:
    def __init__(self, telegram_interface):
        self.telegram = telegram_interface

    async def request_confirmation(self, trade):
        decision = await self.telegram.send_confirmation(trade)

        if decision is None:
            print("Telegram timeout. Falling back to CLI...")
            decision = await cli_confirmation(trade)

        return decision