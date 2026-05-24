from nonebot import on_keyword
from nonebot.adapters.qq import Event
from nonebot.rule import Rule
from qqbot.src.plugins.fox_data import get_user, update_user

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

def get_exp_for_level(level):
    return 50 * level * (level + 1) // 2

async def add_exp(user, amount, action_name):
    if not user.fox:
        return "你还没有狐狸，快来养一只吧！"
    fox = user.fox
    level = fox["level"]
    exp = fox["exp"]
    needed = get_exp_for_level(level)
    exp += amount
    level_up = False
    while exp >= needed and level < 10:
        exp -= needed
        level += 1
        needed = get_exp_for_level(level)
        level_up = True
    fox["level"] = level
    fox["exp"] = exp
    user.update_max_stamina()
    if level >= 10:
        # 毕业逻辑
        if fox["species_id"] not in user.pokedex:
            user.pokedex.append(fox["species_id"])
        user.fox = None
        update_user(user)
        return f"🎉 恭喜！你的狐狸已满10级，成功收录至图鉴！现在你可以抽取新的狐狸了。"
    update_user(user)
    if level_up:
        return f"🎉 {action_name}成功！你的狐狸升到了 {level} 级！"
    else:
        return f"✅ {action_name}成功，狐狸获得了 {amount} 经验。"

feed_keyword = on_keyword({"喂食"}, rule=not_command_start(), block=True)
@feed_keyword.handle()
async def feed(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    if user.items["food"] <= 0:
        await feed_keyword.finish("食物不足，请前往商店购买。")
    user.items["food"] -= 1
    msg = await add_exp(user, 30, "喂食")
    await feed_keyword.finish(msg)

play_keyword = on_keyword({"玩耍"}, rule=not_command_start(), block=True)
@play_keyword.handle()
async def play(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    if user.items["toy"] <= 0:
        await play_keyword.finish("玩具不足，请前往商店购买。")
    user.items["toy"] -= 1
    msg = await add_exp(user, 25, "玩耍")
    await play_keyword.finish(msg)

study_keyword = on_keyword({"学习"}, rule=not_command_start(), block=True)
@study_keyword.handle()
async def study(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    if user.items["book"] <= 0:
        await study_keyword.finish("书册不足，请前往商店购买。")
    user.items["book"] -= 1
    msg = await add_exp(user, 40, "学习")
    await study_keyword.finish(msg)