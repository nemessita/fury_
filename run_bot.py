# run_bot.py

import time
import logging
from craiglist_bot import bot
from debug_helper import setup_logging

if __name__ == "__main__":
    setup_logging()
    logging.info("==============================")
    logging.info("СИСТЕМА ЗАПУЩЕНА (Polling...)")
    logging.info("Ожидание команды /start в Telegram")
    logging.info("==============================")
    
    while True:
        try:
            bot.remove_webhook()
            bot.polling(none_stop=True, interval=0, timeout=40)
        except Exception as e:
            logging.error(f"Ошибка Polling (рестарт через 15 сек): {e}")
            time.sleep(15)