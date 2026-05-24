from nonebot import on_command, on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import MessageSegment,Event

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

picture_keyword = on_keyword({"今日老婆", "老婆", "wife", "二次元"}, rule=not_command_start(), block=True)

picture_cmd = on_command("今日老婆", aliases={"老婆","wife","二次元"}, block=True)

async def send_photo():
    api_url = "https://api.yppp.net/api.php"

    await picture_cmd.finish(MessageSegment.image(url=api_url))

@picture_keyword.handle()
async def handle_keyword():
    await send_photo()

@picture_cmd.handle()
async def handle_cmd():
    await send_photo()