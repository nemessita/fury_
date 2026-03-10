import telebot
import asyncio
import aiohttp
import logging
import threading
import random
from craiglist_soup import scrape
from config import BOT_TOKEN

bot = telebot.TeleBot(BOT_TOKEN)
processed_posts = set()
monitoring_started = False

async def download_image(url):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=15) as response:
                if response.status == 200:
                    return await response.read()
    except:
        return None

async def monitoring_task(chat_id):
    global processed_posts
    while True:
        try:
            cars = await scrape()
            new_count = 0
            
            for car in cars:
                if car['url'] not in processed_posts:
                    if len(processed_posts) == 0:
                        processed_posts.add(car['url'])
                        continue
                        
                    car_info = f"🚗 {car['title']}\n💰 {car['price']}\n🔗 {car['url']}"
                    try:
                        if car.get('image_path'):
                            img_data = await download_image(car['image_path'])
                            if img_data:
                                bot.send_photo(chat_id, img_data, caption=car_info)
                            else:
                                bot.send_message(chat_id, car_info)
                        else:
                            bot.send_message(chat_id, car_info)
                        
                        new_count += 1
                        await asyncio.sleep(1.2) 
                    except Exception as e:
                        logging.error(f"Ошибка отправки: {e}")
                    
                    processed_posts.add(car['url'])

            # ОТЧЕТ В ТЕРМИНАЛ: Бот сообщает, что он закончил круг и работает корректно
            if new_count > 0:
                logging.info(f"✅ Бот работает: Найдено новых авто: {new_count}")
            else:
                logging.info("📡 Бот запущен и работает: новых объявлений пока нет.")
            
        except Exception as e:
            logging.error(f"⚠️ Ошибка в цикле (бот продолжает работу): {e}")
        
        # Случайная пауза 20-50 секунд
        wait_time = random.randint(20, 50)
        await asyncio.sleep(wait_time)

def run_background_loop(chat_id):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(monitoring_task(chat_id))

@bot.message_handler(commands=['start'])
def start_handler(message):
    global monitoring_started
    if not monitoring_started:
        bot.send_message(message.chat.id, "🎯 Поиск запущен! Отчеты каждые 20-50 сек.")
        monitoring_started = True
        t = threading.Thread(target=run_background_loop, args=(message.chat.id,), daemon=True)
        t.start()
    else:
        bot.send_message(message.chat.id, "🚀 Бот уже ведет поиск.")