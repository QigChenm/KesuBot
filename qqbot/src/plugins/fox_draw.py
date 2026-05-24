import random
from nonebot import on_command, on_keyword
from nonebot.adapters.qq import MessageSegment, Event
from nonebot.rule import Rule
from qqbot.src.plugins.fox_data import get_user, update_user, load_species

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")

    return Rule(_not_command_start)


draw_keyword = on_keyword({"抽狐狸", "召唤狐狸"}, rule=not_command_start(), block=True)
draw_cmd = on_command("抽狐狸", aliases={"召唤狐狸"}, block=True)


async def do_draw(user_id: str):
    user = get_user(user_id)
    if user.fox is not None:
        return "你已经有一只狐狸啦！请先养大它，或者去图鉴收录后再抽新的～"

    species_list = load_species()
    # 按稀有度抽取
    r = random.random()
    if r < 0.8:
        rarity = 3
    elif r < 0.99:
        rarity = 4
    else:
        rarity = 5

    candidates = [s for s in species_list if s["rarity"] == rarity]
    if not candidates:
        candidates = species_list  # 降级
    selected = random.choice(candidates)

    user.fox = {
        "species_id": selected["id"],
        "level": 1,
        "exp": 0,
        "nickname": selected["name"]  # 默认昵称
    }
    update_user(user)
    return f"✨ 恭喜！你召唤到了 **{selected['name']}**（{rarity}星）✨\n{selected['desc']}"


@draw_keyword.handle()
async def handle_keyword(event: Event):
    user_id = str(event.get_user_id())
    msg = await do_draw(user_id)
    await draw_keyword.finish(MessageSegment.text(msg))


@draw_cmd.handle()
async def handle_cmd(event: Event):
    user_id = str(event.get_user_id())
    msg = await do_draw(user_id)
    await draw_cmd.finish(MessageSegment.text(msg))