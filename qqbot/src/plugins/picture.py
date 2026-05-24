from nonebot import on_command, on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import MessageSegment,Event

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

picture_keyword = on_keyword({"今日摄影", "今日美图", "picture", "photo","图片",
                              "摄影","摄影图片","美图"}, rule=not_command_start(), block=True)

picture_cmd = on_command("今日摄影", aliases={"今日美图","picture", "photo",
                                          "图片","摄影","摄影图片","美图"}, priority=10, block=True)

@picture_cmd.handle()
@picture_keyword.handle()
async def send_photo():
    api_url = "https://picsum.photos/1920/1080"  # Lorem Picsum 随机摄影图

    await picture_cmd.finish(MessageSegment.image(url=api_url))
