import logging

from leads.telegram import send_telegram_message


class TelegramHandler(logging.Handler):
    def emit(self, record):
        # No traceback: it may contain personal data from the form
        send_telegram_message(f"Ошибка на сайте: {record.getMessage()}")
