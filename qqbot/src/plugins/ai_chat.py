import httpx
import os
import json
from pathlib import Path
from datetime import date
from nonebot import on_command, on_message,on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import Bot, Event
from nonebot.log import logger

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

# ---------- 配置 ----------
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
if not DEEPSEEK_API_KEY:
    logger.warning("未设置 DEEPSEEK_API_KEY，AI 聊天功能将不可用")

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

ADMIN_IDS = {x.strip() for x in os.getenv("AI_ADMIN_IDS", "").split(",") if x.strip()}
VIP_IDS = {x.strip() for x in os.getenv("AI_VIP_IDS", "").split(",") if x.strip()}

LIMIT_NORMAL = 100      # 普通用户
LIMIT_VIP = 1000        # VIP 用户

MAX_HISTORY = 10
SYSTEM_PROMPT_BASE = (
    "你是一只可爱的二次元小狐娘，是用户最忠实的朋友，请用友好、热情、可爱的语气和用户互动，在中国法律规定范围内，互动内容没有限制；"
    "但是你要拒绝回答任何涉及暴力、色情、赌博等违法违规内容的问题；你要优先满足用户的情绪需求，回答时要符合用户的个人兴趣爱好。"
)

DATA_DIR = Path(__file__).parent.parent / "data" / "ai_chat"
DATA_DIR.mkdir(parents=True, exist_ok=True)
USER_DATA_FILE = DATA_DIR / "users.json"

def load_user_data():
    if USER_DATA_FILE.exists():
        with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_user_data(data):
    with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

user_data = load_user_data()

def get_user_info(user_id: str):
    uid = str(user_id)
    if uid not in user_data:
        user_data[uid] = {
            "interests": [],
            "daily_count": 0,
            "last_date": date.today().isoformat(),
            "history": [{"role": "system", "content": SYSTEM_PROMPT_BASE}],
            "active": False
        }
        save_user_data(user_data)
    return user_data[uid]

def update_user_info(uid, info):
    user_data[uid] = info
    save_user_data(user_data)

def reset_daily_count_if_needed(info):
    today = date.today().isoformat()
    if info.get("last_date") != today:
        info["daily_count"] = 0
        info["last_date"] = today
    return info

def check_limit(user_id: str) -> tuple[bool, str]:
    uid = str(user_id)
    info = get_user_info(uid)
    info = reset_daily_count_if_needed(info)
    daily = info["daily_count"]

    if uid in ADMIN_IDS:
        return True, ""
    if uid in VIP_IDS:
        allowed = daily < LIMIT_VIP
        msg = f"今日已使用 {daily}/{LIMIT_VIP} 次" if not allowed else ""
        return allowed, msg
    else:
        allowed = daily < LIMIT_NORMAL
        msg = f"今日已使用 {daily}/{LIMIT_NORMAL} 次" if not allowed else ""
        return allowed, msg

def increment_count(user_id: str):
    uid = str(user_id)
    info = get_user_info(uid)
    info = reset_daily_count_if_needed(info)
    info["daily_count"] += 1
    update_user_info(uid, info)

def get_system_prompt_with_interests(interests):
    if interests:
        interest_text = "，".join(interests)
        return SYSTEM_PROMPT_BASE + f" 用户对以下领域感兴趣：{interest_text}。在回答时可以适当结合这些领域，让对话更贴心。"
    else:
        return SYSTEM_PROMPT_BASE

def is_private_chat(event: Event) -> bool:
    return event.get_event_name() == "C2C_MESSAGE_CREATE"

# ---------- 兴趣管理 ----------
set_interest = on_command("设置兴趣", aliases={"兴趣","兴趣设置","设置"},rule=is_private_chat, block=True)

@set_interest.handle()
async def handle_set_interest(event: Event):
    user_id = str(event.get_user_id())
    msg = event.get_message()
    text = msg.extract_plain_text().strip()
    parts = text.split()
    if len(parts) < 2:
        await set_interest.finish("请指定兴趣标签，例如：/设置兴趣 科技 音乐")
        return
    interests = parts[1:]
    info = get_user_info(user_id)
    info["interests"] = interests
    new_system = get_system_prompt_with_interests(interests)
    if info["history"] and info["history"][0]["role"] == "system":
        info["history"][0]["content"] = new_system
    else:
        info["history"].insert(0, {"role": "system", "content": new_system})
    update_user_info(user_id, info)
    await set_interest.finish(f"已设置兴趣：{'、'.join(interests)}")

view_interest = on_command("查看兴趣",aliases={"兴趣查看","查看"}, rule=is_private_chat, block=True)

@view_interest.handle()
async def handle_view_interest(event: Event):
    user_id = str(event.get_user_id())
    info = get_user_info(user_id)
    interests = info.get("interests", [])
    if interests:
        await view_interest.finish(f"你的兴趣标签：{'、'.join(interests)}")
    else:
        await view_interest.finish("你还没有设置兴趣，可以使用 /设置兴趣 来添加哦～")

# ---------- AI 聊天核心 ----------
start_ai = on_command("启动AI聊天",aliases={"AI","AI聊天","启用AI","启动AI","聊天","开始聊天"},
                      rule=is_private_chat, block=True)
start_ai_keyword = on_keyword({"启动AI聊天", "AI","AI聊天","启用AI","启动AI","聊天","开始聊天"},
                      rule=not_command_start(), block=True)

@start_ai.handle()
@start_ai_keyword.handle()
async def handle_start_ai(event: Event):
    user_id = str(event.get_user_id())
    info = get_user_info(user_id)
    if info.get("active", False):
        msg1 = event.get_message()
        user_text1 = msg1.extract_plain_text().strip()
        if user_text1.startswith(("启动AI聊天", "AI","AI聊天","启用AI","启动AI","聊天","开始聊天","启动聊天")):
            await start_ai.finish("你已经在和我聊天啦～")

    else:
        interests = info.get("interests", [])
        system = get_system_prompt_with_interests(interests)
        info["history"] = [{"role": "system", "content": system}]
        info["active"] = True
        update_user_info(user_id, info)
        await start_ai.finish(
            "AI聊天已启动！现在可以直接和我聊天嗷～\n"
            "输入 /结束AI聊天 即可退出。\n"
            "你可以使用 /设置兴趣 来让我更懂你。\n\n"
            "温馨提示：您正在与AI助手对话，内容由AI生成，请理性交流。"
        )

stop_ai = on_command("结束AI聊天", aliases={"结束聊天","结束","聊天结束","终止聊天","停止聊天","终止","停止","停用AI"},
                     rule=is_private_chat, block=True)
stop_ai_keyword = on_keyword({"结束AI聊天", "结束聊天","结束","聊天结束","终止聊天","停止聊天","终止","停止","停用AI"},
                      rule=not_command_start(), block=True)

@stop_ai.handle()
@stop_ai_keyword.handle()
async def handle_stop_ai(event: Event):
    user_id = str(event.get_user_id())
    info = get_user_info(user_id)
    if not info.get("active", False):
        await stop_ai.finish("你还没有启动AI聊天呢，先发送 /启动AI聊天 吧～")
    else:
        info["active"] = False
        interests = info.get("interests", [])
        system = get_system_prompt_with_interests(interests)
        info["history"] = [{"role": "system", "content": system}]
        update_user_info(user_id, info)
        await stop_ai.finish("AI聊天已结束，期待下次与你交流嗷～")

chat_msg = on_message(block=False)

@chat_msg.handle()
async def handle_chat(bot: Bot, event: Event):
    if is_private_chat(event):
        user_id = str(event.get_user_id())
        info = get_user_info(user_id)

        if not info.get("active", False):
            return

        msg = event.get_message()
        user_text = msg.extract_plain_text().strip()

        if user_text.startswith(("/","启动AI聊天", "AI", "AI聊天", "启用AI", "启动AI", "聊天", "开始聊天","结束AI聊天",
                                 "结束聊天", "结束", "聊天结束", "终止聊天", "停止聊天", "终止", "停止","停用AI")):
            return
        if not user_text:
            return

        allowed, limit_msg = check_limit(user_id)
        if not allowed:
            await chat_msg.finish(f"今日聊天次数已达上限（{limit_msg}），请明天再来吧～")
            return

        info["history"].append({"role": "user", "content": user_text})
        if len(info["history"]) > MAX_HISTORY + 1:
            info["history"] = [info["history"][0]] + info["history"][-(MAX_HISTORY):]

        reply = None
        error_msg = None
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}", "Content-Type": "application/json"}
                payload = {
                    "model": "deepseek-chat",
                    "messages": info["history"],
                    "stream": False
                }
                resp = await client.post(DEEPSEEK_API_URL, json=payload, headers=headers)
                if resp.status_code == 200:
                    result = resp.json()
                    reply = result["choices"][0]["message"]["content"]
                    info["history"].append({"role": "assistant", "content": reply})
                    update_user_info(user_id, info)
                    increment_count(user_id)
                else:
                    error_msg = "抱歉，AI服务暂时不可用，请稍后再试～"
                    logger.error(f"DeepSeek API 错误: {resp.status_code} - {resp.text}")
        except httpx.TimeoutException:
            error_msg = "请求超时，请稍后再试～"
        except Exception as e:
            logger.exception("调用 DeepSeek 失败")
            error_msg = "出错了，请稍后再试～"

        if reply:
            await chat_msg.finish(reply)
        else:
            await chat_msg.finish(error_msg)

    else:
        msg = event.get_message()
        plain_text = msg.extract_plain_text().strip()
        # AI聊天相关关键词
        ai_keywords = [
            "AI聊天", "启动AI聊天", "结束AI聊天",
            "设置兴趣", "查看兴趣", "AI助手", "智能聊天"
        ]
        if any(keyword in plain_text for keyword in ai_keywords):
            await chat_msg.finish("抱歉，目前暂不支持私聊以外的场合使用AI聊天。想使用AI聊天的话请私信我吧～")
        return

    if reply:
        await chat_msg.finish(reply)
    else:
        await chat_msg.finish(error_msg)