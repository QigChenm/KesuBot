import random
from nonebot import on_keyword
from nonebot.adapters.qq import MessageSegment, Event
from nonebot.rule import Rule
from .fox_data import get_user, update_user, reset_stamina_if_needed
from .fox_data import get_quick_ops

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

STAMINA_COST = {
    "钓鱼": 5,
    "伐木": 8,
    "挖矿": 10,
    "种植": 6,
}

async def do_earn(event: Event, action: str, min_gain: int, max_gain: int, cost_key: str):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    reset_stamina_if_needed(user)
    cost = STAMINA_COST[cost_key]
    if user.stamina < cost:
        await event.get_session().send(f"体力不足（{user.stamina}/{user.max_stamina}），需要 {cost} 体力。")
        return
    user.stamina -= cost
    gain = random.randint(min_gain, max_gain)
    user.gold += gain
    update_user(user)
    await event.get_session().send(f"✅ {action}成功！获得 {gain} 金币，消耗 {cost} 体力。")

fish_keyword = on_keyword({"钓鱼"}, rule=not_command_start(), block=True)
@fish_keyword.handle()
async def fish(event: Event):
    await do_earn(event, "🎣 钓鱼", 5, 20, "钓鱼")

mine_keyword = on_keyword({"挖矿"}, rule=not_command_start(), block=True)
@mine_keyword.handle()
async def mine(event: Event):
    await do_earn(event, "⛏️ 挖矿", 10, 30, "挖矿")

wood_keyword = on_keyword({"伐木"}, rule=not_command_start(), block=True)
@wood_keyword.handle()
async def wood(event: Event):
    await do_earn(event, "🌲 伐木", 8, 25, "伐木")

plant_keyword = on_keyword({"种植"}, rule=not_command_start(), block=True)
@plant_keyword.handle()
async def plant(event: Event):
    await do_earn(event, "🌾 种植", 15, 35, "种植")