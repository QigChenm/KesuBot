from nonebot import on_command, on_keyword
from nonebot.adapters.qq import MessageSegment, Event
from nonebot.rule import Rule

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

# 关键词触发（排除以 / 开头的消息）
menu_keyword = on_keyword({"菜单", "功能", "help", "帮助"}, rule=not_command_start(), block=True)

# 命令触发（带 /）
menu_cmd = on_command("菜单", aliases={"功能", "帮助","help"}, block=True)

async def send_menu(event: Event):
    menu_text = (
        "📋 可苏捏的功能菜单\n\n"
        "1️⃣ 今日摄影\n"
        "   触发词：今日摄影 / 摄影 / 今日美图 / 美图 / 摄影图片 / 图片 / picture / photo\n"
        "   功能：随机发送一张摄影美图\n\n"
        "2️⃣ 今日天气\n"
        "   触发词：今日天气 / 天气 / weather / 查天气\n"
        "   功能：查询当前城市天气，并给出出行建议\n\n"
        "3️⃣ 今日老婆\n"
        "   触发词：今日老婆 / 老婆 / wife / 二次元\n"
        "   功能：每日推荐一位动漫或游戏老婆\n\n"
        "4️⃣ AI聊天\n"
        "   触发词：启动AI聊天 / 启用AI / AI聊天\n"
        "   功能：智能对话助手，支持上下文，可设置对话兴趣。\n提示：请严格遵守国家法律规定，仅限私聊可用～\n\n"
        "5️⃣ 今日运势\n"
        "   触发词：今日运势 / 运势 / 抽签\n"
        "   功能：获取今日运势签文，附随机背景图\n\n"
        "6️⃣ 摸摸狐狸\n"
        "   触发词：摸摸狐狸 / 抱抱狐狸 / 拍拍狐狸\n"
        "   功能：随机发出狐狸的可爱叫声\n\n"
        "7️⃣ 狐仙居\n"
        "   触发词：狐仙居 / 狐狸养成 / 狐狸菜单\n"
        "   功能：养成狐狸，收集图鉴，赚钱升级，丰富的养成玩法\n\n"
        "💡 有什么不懂的就来问可苏捏吧"
    )
    await menu_keyword.finish(MessageSegment.text(menu_text))

@menu_keyword.handle()
async def handle_keyword():
    await send_menu()

@menu_cmd.handle()
async def handle_cmd():
    await send_menu()