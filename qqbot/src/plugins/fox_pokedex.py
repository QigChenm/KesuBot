from nonebot import on_keyword
from nonebot.adapters.qq import Event
from nonebot.rule import Rule
from qqbot.src.plugins.fox_data import get_user, load_species
from .fox_data import get_quick_ops

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

pokedex_keyword = on_keyword({"图鉴"}, rule=not_command_start(), block=True)
@pokedex_keyword.handle()
async def pokedex(event: Event):
    user_id = str(event.get_user_id())
    user = get_user(user_id)
    species_list = load_species()
    collected = user.pokedex
    total = len(species_list)
    collected_names = [s["name"] for s in species_list if s["id"] in collected]
    text = f"📖 狐狸图鉴：{len(collected)}/{total}\n\n"
    if collected_names:
        text += "已收集：\n" + "\n".join(collected_names[:20])  # 限制显示数量
        if len(collected_names) > 20:
            text += "\n..."
    else:
        text += "暂无收集，加油召唤狐狸吧！"
    await pokedex_keyword.finish(text)