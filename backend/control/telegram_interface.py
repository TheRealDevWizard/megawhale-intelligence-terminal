

import asyncio
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, ContextTypes
from config import settings

class TelegramInterface:
    def __init__(self):
        self.application = Application.builder().token(settings.TELEGRAM_TOKEN).build()
        self.pending_confirmations = {}
        self.application.add_handler(CallbackQueryHandler(self.button_handler))

    async def start(self):
        await self.application.initialize()
        await self.application.start()

    async def send_confirmation(self, trade):
        keyboard = [
            [
                InlineKeyboardButton("✅ Approve", callback_data=f"approve:{trade.token}"),
                InlineKeyboardButton("❌ Reject", callback_data=f"reject:{trade.token}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        message = f"""
🐋 MegaWhale CLASS C Trade

Token: {trade.token}
Chain: {trade.chain}
Confidence: {trade.confidence}
Position: {trade.position_percent}%

Approve?
"""

        msg = await self.application.bot.send_message(
            chat_id=settings.BOT_OWNER_ID,
            text=message,
            reply_markup=reply_markup
        )

        self.pending_confirmations[trade.token] = asyncio.Future()
        return await self.wait_for_confirmation(trade.token)

    async def wait_for_confirmation(self, token):
        try:
            return await asyncio.wait_for(
                self.pending_confirmations[token],
                timeout=settings.CONFIRMATION_TIMEOUT
            )
        except asyncio.TimeoutError:
            return None

    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()

        action, token = query.data.split(":")
        if token in self.pending_confirmations:
            if action == "approve":
                self.pending_confirmations[token].set_result(True)
            else:
                self.pending_confirmations[token].set_result(False)