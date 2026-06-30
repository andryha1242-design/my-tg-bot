import os
from pyrogram import Client, filters
from pyrogram.types import Message

# Кэш сообщений в памяти: message_id -> список сообщений
msg_cache = {}

def register(app: Client) -> None:
    # 1. Тихо кэшируем входящие сообщения и медиа
    @app.on_message(~filters.me)
    async def handle_messages(client, message: Message):
        try:
            msg_id = message.id
            user_name = message.from_user.mention if message.from_user else "Аноним"
            chat_name = message.chat.title if message.chat.title else "ЛС"

            msg_type = "Текст"
            local_path = None

            if message.voice:
                msg_type = "🎤 Голосовое сообщение"
                local_path = await message.download()
            elif message.video_note:
                msg_type = "🔵 Кружочек"
                local_path = await message.download()
            elif message.photo:
                msg_type = "🖼️ Фотография"
                local_path = await message.download()
            elif message.video:
                msg_type = "🎥 Видео"
                local_path = await message.download()

            if msg_id not in msg_cache:
                msg_cache[msg_id] = []

            msg_cache[msg_id].append({
                "chat_id": message.chat.id,
                "type": msg_type,
                "text": message.text or message.caption or "",
                "user": user_name,
                "chat": chat_name,
                "file_path": local_path
            })

            if len(msg_cache) > 5000:
                oldest_key = next(iter(msg_cache))
                items = msg_cache.pop(oldest_key)
                for item in items:
                    if item.get("file_path") and os.path.exists(item["file_path"]):
                        os.remove(item["file_path"])
        except Exception as e:
            print(f"[-] Ошибка кэширования: {e}")

    # 2. Ловим ИЗМЕНЕННЫЕ сообщения
    @app.on_edited_message(~filters.me)
    async def handle_edit(client, message: Message):
        try:
            txt = message.text or message.caption
            user = message.from_user.mention if message.from_user else "Аноним"
            chat = message.chat.title if message.chat.title else "ЛС"
            if txt:
                await client.send_message("me", f"✏️ **Сообщение изменено!**\n👤 От: {user}\n📍 Чат: {chat}\n\n**Новый текст:**\n{txt}")
        except Exception as e:
            print(f"[-] Ошибка изменения: {e}")

    # 3. Ловим УДАЛЕННЫЕ сообщения
    @app.on_deleted_messages()
    async def handle_deleted(client, messages: list[Message]):
        for message in messages:
            try:
                msg_id = message.id
                if msg_id in msg_cache:
                    saved_variants = msg_cache.pop(msg_id)
                    for saved in saved_variants:
                        report = f"🗑️ **УДАЛЕНО СООБЩЕНИЕ!**\n👤 От кого: {saved['user']}\n📍 Чат: {saved['chat']}\n📦 Тип: {saved['type']}"
                        if saved['text']:
                            report += f"\n\n**Бывший текст/подпись:**\n{saved['text']}"

                        if saved.get('file_path') and os.path.exists(saved['file_path']):
                            if "Голосовое" in saved['type']:
                                await client.send_voice("me", saved['file_path'], caption=report)
                            elif "Кружочек" in saved['type']:
                                await client.send_video_note("me", saved['file_path'])
                                await client.send_message("me", report)
                            elif "Фотография" in saved['type']:
                                await client.send_photo("me", saved['file_path'], caption=report)
                            elif "Видео" in saved['type']:
                                await client.send_video("me", saved['file_path'], caption=report)
                            os.remove(saved['file_path'])
                        else:
                            await client.send_message("me", report)
            except Exception as e:
                print(f"[-] Ошибка при обработке удаления: {e}")