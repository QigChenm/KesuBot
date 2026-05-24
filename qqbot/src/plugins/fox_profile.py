from nonebot import on_command, on_keyword
from nonebot.adapters.qq import MessageSegment, Event
from nonebot.rule import Rule
from qqbot.src.plugins.fox_data import get_user, load_species
from .fox_data import get_quick_ops

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")

    return Rule(_not_command_start)


profile_keyword = on_keyword({"我的狐狸", "狐狸状态","养成","狐狸养成"}, rule=not_command_start(), block=True)
profile_cmd = on_command("我的狐狸", aliases={"狐狸状态","养成","狐狸养成"}, block=True)


def get_exp_for_level(level):
    return 50 * level * (level + 1) // 2


async def send_profile(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    if not user.fox:
        await profile_keyword.finish("你还没有狐狸，快去「抽狐狸」召唤一只吧～")
        return

    species_list = load_species()
    species = next(s for s in species_list if s["id"] == user.fox["species_id"])
    level = user.fox["level"]
    exp = user.fox["exp"]
    next_exp = get_exp_for_level(level)
    percent = int(exp / next_exp * 100) if next_exp > 0 else 0

    bar_length = 10
    filled = int(percent / 100 * bar_length)
    progress_bar = "█" * filled + "░" * (bar_length - filled)

    text = (
        f"🦊 **{user.fox['nickname']}**（{species['name']}）\n"
        f"⭐ 等级：Lv.{level}\n"
        f"📊 经验：{exp}/{next_exp}  {progress_bar} {percent}%\n\n"
        f"⚡ 体力：{user.stamina}/{user.max_stamina}\n\n" 
        f"💰 金币：{user.gold}\n"
        f"🍖 食物：{user.items['food']}\n"
        f"🧸 玩具：{user.items['toy']}\n"
        f"📚 书册：{user.items['book']}\n\n"
        "🔽 你可以：\n"
        "• 喂食（消耗食物，+经验）\n"
        "• 玩耍（消耗玩具，+经验）\n"
        "• 学习（消耗书册，+经验）\n"
        "• 赚钱（多种方式）\n"
        "• 商店（购买道具）\n"
        "💡 直接发送「喂食」「玩耍」「学习」等指令即可。"
    )
    text += get_quick_ops()
    await profile_keyword.finish(MessageSegment.text(text))

@profile_keyword.handle()
async def handle_keyword(event: Event):
    await send_profile(event)


@profile_cmd.handle()
async def handle_cmd(event: Event):
    await send_profile(event)