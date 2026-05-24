from nonebot import on_keyword
from nonebot.adapters.qq import MessageSegment, Event
from nonebot.rule import Rule
from .fox_data import get_user, update_user
from .fox_data import get_quick_ops

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")

    return Rule(_not_command_start)


ITEM_MAP = {
    "食物": "food",
    "玩具": "toy",
    "书册": "book",
}

PRICE_MAP = {
    "食物": 10,
    "玩具": 15,
    "书册": 20,
}

shop_keyword = on_keyword({"商店"}, rule=not_command_start(), block=True)


@shop_keyword.handle()
async def shop(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    shop_text = (
        "🏪 **狐狸杂货铺**\n\n"
        "🍖 食物：10金币/个\n"
        "🧸 玩具：15金币/个\n"
        "📚 书册：20金币/个\n\n"
        "购买方式：发送「买 物品 数量」，例如「买 食物 5」"
    )
    shop_text += get_quick_ops()
    await shop_keyword.finish(shop_text)


buy_keyword = on_keyword({"买"}, rule=not_command_start(), block=True)


@buy_keyword.handle()
async def buy(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    msg = event.get_message()
    plain = msg.extract_plain_text().strip()
    parts = plain.split()

    if len(parts) < 3:
        await buy_keyword.finish("格式错误，请发送：买 物品 数量（例如：买 食物 5）")
        return

    item_cn = parts[1]
    try:
        num = int(parts[2])
        if num <= 0:
            raise ValueError
    except ValueError:
        await buy_keyword.finish("数量必须是正整数。")
        return

    if item_cn not in ITEM_MAP:
        await buy_keyword.finish(f"物品「{item_cn}」不存在，只能购买：食物、玩具、书册")
        return

    cost = PRICE_MAP[item_cn] * num
    if user.gold < cost:
        await buy_keyword.finish(f"金币不足，需要 {cost} 金币。")
        return

    user.gold -= cost
    item_key = ITEM_MAP[item_cn]
    user.items[item_key] += num
    update_user(user)

    await buy_keyword.finish(f"购买成功！你获得了 {num} 个{item_cn}，花费 {cost} 金币。")