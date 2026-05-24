from nonebot import on_command, on_keyword
from nonebot.adapters.qq import MessageSegment, Event
from nonebot.rule import Rule
from .fox_data import get_user, update_user
from datetime import date
from .fox_data import get_quick_ops

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

menu_keyword = on_keyword({"狐仙居", "狐狸菜单","game"}, rule=not_command_start(), block=True)
menu_cmd = on_command("狐狸菜单", aliases={"狐仙居", "game"}, block=True)

fox_shortcut = on_keyword({"狐狸"}, rule=not_command_start(), block=True)

@fox_shortcut.handle()
async def handle_fox_shortcut(event: Event):
    msg = event.get_message()
    plain_text = msg.extract_plain_text().strip()
    if plain_text == "狐狸":
        await send_menu(event)
    # 否则忽略（让其他处理器处理）

async def send_menu(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    menu_text = (
        "🏮 狐仙居 🏮\n\n"
        f"💰 金币：{user.gold}\n"
        "🔮 当前功能：\n"
        "1. 🎲 抽狐狸\n"
        "2. 🦊 我的狐狸\n"
        "3. 🎣 赚钱（钓鱼/挖矿/伐木/种植）\n"
        "4. 🏪 商店\n"
        "5. 📖 狐狸图鉴\n"
        "6. 💝 每日签到\n\n"
        "💡 直接发送功能名称即可使用。"
    )
    menu_text += get_quick_ops()
    await menu_keyword.finish(MessageSegment.text(menu_text))

@menu_keyword.handle()
async def handle_keyword(event: Event):
    await send_menu(event)

@menu_cmd.handle()
async def handle_cmd(event: Event):
    await send_menu(event)

sign_keyword = on_keyword({"签到"}, rule=not_command_start(), block=True)
sign_cmd=on_command("签到",block=True)

@sign_cmd.handle()
@sign_keyword.handle()
async def sign(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    today = date.today().isoformat()
    if user.last_daily == today:
        await sign_keyword.finish("今天已经签到过了，明天再来吧～")
    user.last_daily = today
    user.gold += 50
    update_user(user)
    await sign_keyword.finish("💝 签到成功！获得50金币。")