import os
import asyncio
from pyrogram import Client
from bot.handlers.media import register

session = os.environ.get("PYROGRAM_SESSION_STRING")

async def main():
    if not session:
        print("[-] Ошибка: Переменная окружения PYROGRAM_SESSION_STRING не задана!")
        return
    app = Client("my_userbot", session_string=session)
    register(app)
    print("[+] Бот успешно запущен в облаке 24/7!")
    await app.start()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())