# ? Автор: Kamuna
# meta developer: @QModules


from .. import loader, utils
from telethon.tl.types import Message
from telethon.tl.functions.channels import GetParticipantsRequest
from telethon.tl.types import ChannelParticipantsSearch
from telethon.tl.types import Channel, Chat
import asyncio


@loader.tds
class UsListMod(loader.Module):
    """Выводит список участников группы в"""
    strings = {
        "name": "UsList",
        "fetching": "🔍 Собираю список участников...",
        "no_group": "❌ Эта команда работает только в группах или каналах!",
        "no_members": "😔 Не удалось найти участников!",
        "result": "📋 Список участников:\n\n{result}"
    }


    async def uscmd(self, message: Message):
        """Команда .us — показывает список участников группы"""
        chat = await message.get_chat()
        
        # Проверяем, что команда вызвана в группе или канале
        if not isinstance(chat, (Chat, Channel)):
            await utils.answer(message, self.strings["no_group"])
            return


        await utils.answer(message, self.strings["fetching"])
        
        try:
            # Получаем участников группы
            participants = []
            offset = 0
            limit = 200  # Telegram API лимит на один запрос
            
            while True:
                result = await self.client(GetParticipantsRequest(
                    channel=chat,
                    filter=ChannelParticipantsSearch(""),
                    offset=offset,
                    limit=limit,
                    hash=0
                ))
                
                participants.extend(result.users)
                offset += len(result.users)
                
                # Если получено меньше участников, чем лимит, значит это конец списка
                if len(result.users) < limit:
                    break


            if not participants:
                await utils.answer(message, self.strings["no_members"])
                return


            # Формируем список в формате (ID) (Имя пользователя)
            result_text = ""
            for user in participants:
                # Формируем имя: first_name + last_name (если есть)
                full_name = user.first_name or ""
                if user.last_name:
                    full_name += f" {user.last_name}"
                full_name = full_name.strip() or "NoName"  # Если имени нет, используем "NoName"
                result_text += f"({user.id}) {full_name}\n"
            
            # Разбиваем сообщение, если оно слишком длинное (ограничение Telegram ~4096 символов)
            chunks = [result_text[i:i + 4000] for i in range(0, len(result_text), 4000)]
            
            for chunk in chunks:
                await utils.answer(message, self.strings["result"].format(result=chunk))
                await asyncio.sleep(1)  # Задержка для избежания флуд-лимита
                
        except Exception as e:
            await utils.answer(message, f"❌ Ошибка: {str(e)}")