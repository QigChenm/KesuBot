import httpx
import os
from nonebot import on_command,on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import Bot, Event, MessageSegment

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

JUHE_APPKEY_WECHAT = os.getenv("JUHE_APPKEY_WECHAT", "")

moment_cmd = on_command("文案推送", aliases={"朋友圈文案" ,"文案", "发圈", "朋友圈"}, block=True)
moment_keyword = on_keyword({"文案推送", "朋友圈文案","文案", "发圈", "朋友圈"}, rule=not_command_start(), block=True)

@moment_keyword.handle()
@moment_cmd.handle()
async def handle_moment(event: Event):
    """获取随机朋友圈文案"""
    if not JUHE_APPKEY_WECHAT:
        await moment_cmd.finish("❌ 朋友圈文案功能暂未配置，请联系管理员添加 AppKey")
        return

    try:
        async with httpx.AsyncClient() as client:
            # 请求朋友圈文案API
            params = {
                "key": JUHE_APPKEY_WECHAT
            }
            resp = await client.get(
                "http://apis.juhe.cn/fapigx/pyqwenan/query",
                params=params,
                timeout=10
            )

            if resp.status_code != 200:
                await moment_cmd.finish("🌐 网络请求失败，请稍后再试～")
                return

            data = resp.json()

            # 检查返回状态
            if data.get("error_code") == 0:
                result = data.get("result", {})
                content = result.get("content", "✨ 今天也要开心嗷～")
                source = result.get("source", "")

                reply = f"📝 **朋友圈文案**\n\n"
                reply += f"「{content}」\n"
                if source and source != "佚名":
                    reply += f"\n—— {source}"
                reply += f"\n\n复制发送，主人今天的朋友圈文案就它啦！"

                await moment_cmd.finish(reply)
            else:
                # 处理错误码
                error_msg = data.get("reason", "未知错误")
                await moment_cmd.finish(f"❌ 获取文案失败：{error_msg}")

    except httpx.TimeoutException:
        await moment_cmd.finish("⏰ 请求超时，请稍后再试～")
    except Exception as e:
        pass