import urllib.request
import urllib.parse
import json
import time
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = "8923281790:AAGNcjjpUR44kw5xDXg4KkrjgqUiCPFYaXc"
URL = f"https://telegram.org{TOKEN}/"

# Хакерский микро-сервер, чтобы Render думал, что это сайт и не тушил бота
class SimpleWebserver(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bot is alive and running!")

def run_web_server():
    server = HTTPServer(("0.0.0.0", 10000), SimpleWebserver)
    server.serve_forever()

def send_message(chat_id, text, reply_markup=None):
    data = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if reply_markup: data["reply_markup"] = json.dumps(reply_markup)
    req_data = urllib.parse.urlencode(data).encode("utf-8")
    try: urllib.request.urlopen(URL + "sendMessage", req_data, timeout=5)
    except: pass

def get_updates(offset=None):
    req_url = URL + "getUpdates?timeout=10"
    if offset: req_url += f"&offset={offset}"
    try:
        response = urllib.request.urlopen(req_url, timeout=15)
        return json.loads(response.read().decode("utf-8"))
    except: return {"result": []}

def bot_loop():
    offset = None
    while True:
        updates = get_updates(offset)
        for update in updates.get("result", []):
            offset = update["update_id"] + 1
            if "message" not in update: continue
            message = update["message"]
            chat_id = message["chat"]["id"]
            text = message.get("text", "")
            first_name = message["from"].get("first_name", "Брат")

            if text == "/start":
                kb = {"keyboard": [[{"text": "🎁 Получить бесплатный Гайд"}]], "resize_keyboard": True}
                send_message(chat_id, f"Приветствую, {first_name}! 🧠\n\nНа связи автоматический ассистент Дмитрия Мостмана — ментора и эксперта практической психологии.\n\nДмитрий подготовил для вас краткий практический Гайд по устранению беспокойства. Нажмите на кнопку ниже, чтобы забрать подарок:", kb)
            elif text == "🎁 Получить бесплатный Гайд":
                kb = {"keyboard": [[{"text": "🎯 Пройти экспресс-диагностику"}]], "resize_keyboard": True}
                send_message(chat_id, "📚 Ваш Гайд «Устранение беспокойства и чрезмерного волнения» готов к чтению!\n\n👉 [Скачать Гайд по прямой ссылке](https://t.me)\n\nВ этом руководстве собраны мощные техники: от медитации 'анапанасати' до квадратичного дыхания.\n\nЧтобы понять, какая техника поможет именно вам, рекомендуем пройти минутный тест-диагностику. Нажмите кнопку ниже:", kb)
            elif text == "🎯 Пройти экспресс-диагностику":
                kb = {"keyboard": [[{"text": "Да, часто накрывает"}, {"text": "Нет, держусь спокойно"}]], "resize_keyboard": True}
                send_message(chat_id, "Вопрос 1 из 2:\n\nБывают ли у вас моменты внезапной паники, сильной тревоги или панических атак?", kb)
            elif text in ["Да, часто накрывает", "Нет, держусь спокойно"]:
                kb = {"keyboard": [[{"text": "🎁 Получить бесплатный Гайд"}]], "resize_keyboard": True}
                send_message(chat_id, "🎯 Диагностика завершена!\n\nВсе проблемы порождаются внутренними установками. Дмитрий Мостман готов помочь лично вам выйти из тупиковой ситуации.\n\nСделайте значимый шаг к новой жизни — напишите Дмитрию прямо сейчас, чтобы записаться на БЕСПЛАТНУЮ диагностическую консультацию!\n\n👉 Ссылка для записи: @dmitriymostman", kb)
        time.sleep(1)

if __name__ == "__main__":
    print("Запуск со всеми портами и маскировкой под сайт...")
    # Запускаем сайт-обманку в отдельном потоке
    threading.Thread(target=run_web_server, daemon=True).start()
    # Запускаем самого бота
    bot_loop()
