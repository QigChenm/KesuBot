from nonebot import on_command, on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import MessageSegment,Event

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

intro_keyword = on_keyword({"介绍", "introduce", "关于", "你是谁","关于你自己"}, rule=not_command_start(), block=True)

intro_cmd = on_command("介绍", aliases={"introduce", "关于", "你是谁","关于你自己"}, block=True)

async def send_intro():
    intro_text = (
        "嗨～我是可苏捏酱，你的全能型QQ小助手！✨\n"
        "我有好多神奇的小本领，让我一个一个告诉你吧：\n"
        "📸 今日摄影：随机送你一张绝美摄影图，治愈你的每一天～\n"
        "☀️ 今日天气：查天气、给建议，出门再也不怕忘带伞啦！\n"
        "🦊 今日老婆：每日随机推荐一位动漫/游戏老婆，满足你的二次元魂！\n"
        "🧠 AI聊天：超智能的AI聊天，懂你兴趣，陪你唠嗑，只在私聊哦～\n"
        "🎲 狐狸游戏：养成专属小狐狸，抽卡、升级、收集图鉴，超多玩法！\n"
        "🦊 摸摸狐狸：发出可爱叫声，随便撸，随便摸～\n"
        "🌸 今日运势：每日运势签文+随机美图，看看你今天运气如何！\n"
        "🎙️ 角色语音：播放动漫/游戏角色语音，声控福利！\n"
        "💬 只要在私聊里跟我说说话，就能召唤我～\n"
        "🎀 我会一直在这里，做你最贴心的小助手！\n"
        "有什么想玩的，尽管告诉我吧！ 😘"
    )

    await intro_cmd.finish(MessageSegment.text(intro_text))

@intro_keyword.handle()
async def handle_keyword():
    await send_intro()

@intro_cmd.handle()
async def handle_cmd():
    await send_intro()