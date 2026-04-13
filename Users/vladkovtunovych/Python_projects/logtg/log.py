import rumps
from telethon import TelegramClient, events
import asyncio
import threading
import datetime
import os
import tkinter as tk
from tkinter import filedialog

# === Telegram API ===
api_id = 21403623
api_hash = '2931a8aeee49063dd979263ddd241da0'
phone_number = '+380983501782'
client = TelegramClient("tg_logger_session", api_id, api_hash)

# === Глобальні змінні
log_dir = os.path.expanduser("~/telegram_logs")
os.makedirs(log_dir, exist_ok=True)

class TelegramLoggerApp(rumps.App):
    def __init__(self):
        super().__init__("🧠 TG Logger", quit_button=None)
        self.chat_toggles = {}  # {chat_id: bool}
        self.chat_titles = {}   # {chat_id: "Chat Title"}

        # Основне меню
        self.menu = [
            rumps.MenuItem("📡 Оновити чати", callback=self.refresh_chats),
            rumps.MenuItem("📂 Змінити папку збереження", callback=self.choose_log_folder),
            None,  # розділювач
            rumps.MenuItem("❌ Вийти", callback=self.quit_app),
        ]

        # Запускаємо Telegram в окремому потоці
        threading.Thread(target=self.init_telegram, daemon=True).start()

    def init_telegram(self):
        asyncio.run(self.start_and_load_chats())

    async def start_and_load_chats(self):
        await client.start(phone=phone_number)
        dialogs = await client.get_dialogs()

        for dialog in dialogs:
            if not dialog.is_user and not dialog.is_group and not dialog.is_channel:
                continue

            chat_id = dialog.id
            title = dialog.name or dialog.title or "Без назви"
            self.chat_titles[chat_id] = title
            self.chat_toggles[chat_id] = False  # 🔴 за замовчуванням виключено

            # Меню для кожного чату
            toggle_item = rumps.MenuItem("🔴 Вимкнено", callback=self.toggle_chat)
            toggle_item._chat_id = chat_id

            view_item = rumps.MenuItem("📄 Переглянути лог", callback=self.view_log)
            view_item._chat_id = chat_id

            menu_item = rumps.MenuItem(title)
            menu_item.menu = [toggle_item, view_item]
            self.menu.insert_before("❌ Вийти", menu_item)

        # === Логування повідомлень ===
        @client.on(events.NewMessage)
        async def handler(event):
            chat_id = event.chat_id
            if not self.chat_toggles.get(chat_id, False):
                return

            sender = await event.get_sender()
            chat = await event.get_chat()
            title = self.chat_titles.get(chat_id, "Unknown").replace(" ", "_")
            sender_name = sender.username or sender.first_name or "Unknown"
            text = event.raw_text.replace('\n', ' ')
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_line = f"[{timestamp}] {sender_name}: {text}\n"

            file_path = os.path.join(log_dir, f"{title}.txt")
            with open(file_path, "a", encoding="utf-8") as f:
                f.write(log_line)

    def toggle_chat(self, sender):
        chat_id = sender._chat_id
        current = self.chat_toggles.get(chat_id, False)
        self.chat_toggles[chat_id] = not current
        sender.title = "🟢 Увімкнено" if not current else "🔴 Вимкнено"

    def view_log(self, sender):
        chat_id = sender._chat_id
        title = self.chat_titles.get(chat_id, "Unknown").replace(" ", "_")
        file_path = os.path.join(log_dir, f"{title}.txt")
        if not os.path.exists(file_path):
            content = "(Лог ще порожній)"
        else:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()[-4000:]  # обмеження розміру

        rumps.Window(
            message=content,
            title=f"Журнал: {title}",
            default_text="",
            ok="OK"
        ).run()

    def choose_log_folder(self, _):
        root = tk.Tk()
        root.withdraw()
        folder = filedialog.askdirectory()
        if folder:
            global log_dir
            log_dir = folder
            rumps.notification("TG Logger", "", f"Папка змінена:\n{log_dir}")

    def refresh_chats(self, _):
        rumps.notification("TG Logger", "", "🔄 Перезапуск для оновлення...")
        os._exit(0)

    def quit_app(self, _):
        rumps.quit_application()

if __name__ == "__main__":
    TelegramLoggerApp().run()