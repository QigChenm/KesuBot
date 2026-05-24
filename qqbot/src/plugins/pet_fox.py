import random
from nonebot import on_command
from nonebot.plugin.on import on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import Event,MessageSegment

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)


fox_sounds = [
    "🦊 嗷呜～",
    "🦊 嘤嘤嘤～",
    "🦊 啾啾～",
    "🦊 呜呜～",
    "🦊 嗷嗷～",
    "🦊 哼唧～",
    "🦊 咕噜噜～",
    "🦊 呀～",
    "🦊 主人抱抱～"
    "🦊 好舒服嗷～",
    "🦊 最喜欢主人了～",
]

pet_fox_text = on_keyword({"摸摸狐狸","摸摸","抱抱狐狸","抱抱","拍拍狐狸","拍拍"},rule=not_command_start(),block=True)

pet_fox_cmd = on_command("摸摸狐狸", aliases={"摸摸","抱抱狐狸","抱抱","拍拍狐狸","拍拍"},block=True)

async def handle_pet():
    sound = random.choice(fox_sounds)
    await pet_fox_cmd.finish(sound)

@pet_fox_cmd.handle()
async def handle_cmd():
    await handle_pet()

@pet_fox_text.handle()
async def handle_keyword():
    await handle_pet()