import httpx
import random
from nonebot import on_command,on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import Bot, Event, MessageSegment
import os

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

JUHE_APPKEY_JOKE = os.getenv("JUHE_APPKEY_JOKE", "")

joke_cmd = on_command("今日笑话", aliases={"笑话","冷笑话", "笑话大全"}, block=True)
joke_keyword = on_keyword({"今日笑话","笑话","冷笑话", "笑话大全"},rule=not_command_start(),block=True)

@joke_cmd.handle()
@joke_keyword.handle()
async def handle_joke(event: Event):
    try:
        async with httpx.AsyncClient() as client:
            params = {
                "page": random.randint(1, 50),
                "pagesize": 1,
                "key": JUHE_APPKEY_JOKE
            }
            resp = await client.get("http://v.juhe.cn/joke/content/text", params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("error_code") == 0:
                    jokes = data.get("result", {}).get("data", [])
                    if jokes:
                        joke = random.choice(jokes)
                        result = f"😄 {joke.get('content')}"
                        await joke_cmd.finish(result)
                    else:
                        await joke_cmd.finish("暂时没有笑话，请稍后再试")
                else:
                    await joke_cmd.finish(f"获取失败：{data.get('reason')}")
            else:
                await joke_cmd.finish("网络请求失败")
    except Exception as e:
        pass