import httpx
from nonebot import on_command, on_message,on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import Bot, Event
from nonebot.log import logger
import os

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

# ---------- 配置 ----------
JUHE_APPKEY = os.getenv("JUHE_APPKEY_PERSONALITY_TEST", "")
API_GET_QUESTIONS = "http://apis.juhe.cn/fapig/character_test/questions"
API_ANALYSIS = "http://apis.juhe.cn/fapig/character_test/analysis"

# ---------- 本地备选题目（当API不可用时） ----------
LOCAL_QUESTIONS = [
    {"q": "处理许多事情上，你会喜欢", "a": "凭兴所至行事", "b": "按照计划行事", "ia": "prqJ", "ib": "Awzo"},
    {"q": "当你要在一个星期内完成一个大项目，你在开始时候会", "a": "把要做的工作依次列出", "b": "马上动工", "ia": "6l7h", "ib": "PjOx"},
    {"q": "你更倾向于哪种社交方式？", "a": "与少数好友深度交流", "b": "参加大型聚会认识新人", "ia": "s3g5", "ib": "kL8p"},
    {"q": "当你面临压力时，通常会", "a": "找人倾诉", "b": "独自消化", "ia": "mN2q", "ib": "vB9r"},
]
LOCAL_RESULTS = {
    "prqJ,6l7h,s3g5,mN2q": "你是物流师（ISTJ）类型，脚踏实地、注重细节，是可靠的实践者。",
    "Awzo,PjOx,kL8p,vB9r": "你是冒险家（ISFP）类型，热爱自由、善于感知美，是灵活的艺术家。",
    # 其他组合...
}

# ---------- 用户状态存储 ----------
user_test_state = {}  # {user_id: {"questions": [], "answers": [], "current_index": 0, "level": ""}}

# ---------- API 调用函数 ----------
async def fetch_questions(level: str = ""):
    """从API获取题目列表，返回题目列表，失败时返回None"""
    if not JUHE_APPKEY:
        return None
    params = {"key": JUHE_APPKEY}
    if level:
        params["level"] = level
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(API_GET_QUESTIONS, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("error_code") == 0:
                    return data.get("result", [])
                else:
                    logger.error(f"获取题目失败: {data.get('reason')}")
            else:
                logger.error(f"HTTP {resp.status_code}")
        except Exception as e:
            logger.exception("获取题目异常")
    return None

async def analyze_answers(answers_str: str):
    """提交答案到分析接口，返回结果字典，失败返回None"""
    if not JUHE_APPKEY:
        return None
    params = {"key": JUHE_APPKEY, "answers": answers_str}
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(API_ANALYSIS, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("error_code") == 0:
                    return data.get("result", {})
                else:
                    logger.error(f"分析失败: {data.get('reason')}")
            else:
                logger.error(f"HTTP {resp.status_code}")
        except Exception as e:
            logger.exception("分析异常")
    return None

def format_result(result: dict) -> str:
    """格式化API返回的结果为可读文本"""
    if not result:
        return "测试完成，但无法解析结果。"
    parts = []
    if result.get("alphabet"):
        parts.append(f"人格字母：{result['alphabet']}")
    if result.get("vocabulary"):
        parts.append(f"人格英文：{result['vocabulary']}")
    if result.get("occupation"):
        parts.append(f"人格中文：{result['occupation']}")
    if result.get("summarize"):
        summarize = " ".join(result["summarize"])
        parts.append(f"概述：{summarize}")
    if result.get("desc"):
        desc = " ".join(result["desc"])
        parts.append(f"描述：{desc}")
    if result.get("characteristic"):
        for char in result["characteristic"]:
            title = char.get("title", "")
            desc_list = char.get("desc", [])
            if title and desc_list:
                desc_text = " ".join(desc_list)
                parts.append(f"特点：{title} - {desc_text}")
    return "\n\n".join(parts) if parts else "测试完成，结果详情请查看。"

def local_result(answers: list) -> str:
    """本地备选结果，根据答案字符串返回"""
    ans_str = ",".join(answers)
    return LOCAL_RESULTS.get(ans_str, "你是一个独特的人，有着自己的风格！")

# ---------- 命令定义 ----------
personality_test = on_command("性格测试", aliases={"心理测试", "MBTI"}, block=True)
personality_test_keyword = on_keyword({"性格测试", "心理测试", "MBTI"}, rule=not_command_start(), block=True)

@personality_test_keyword.handle()
@personality_test.handle()
async def handle_test_start(event: Event):
    user_id = event.get_user_id()
    if user_id in user_test_state:
        await personality_test.finish("你已经有进行中的测试，请先完成或发送 /结束测试 取消。")
        return
    # 获取题目（支持可选参数 level=senior）
    args = event.get_message().extract_plain_text().strip().split()
    level = ""  # 默认普通（4题）
    if "senior" in args or "高级" in args:
        level = "senior"
    elif "normal" in args or "普通" in args:
        level = ""
    else:
        # 默认使用高级版（12题）
        level = "senior"

    questions = await fetch_questions(level)
    if not questions:
        # API 失败，使用本地题目
        questions = LOCAL_QUESTIONS
        await personality_test.send("⚠️ 使用本地题库进行测试。")
    # 存储状态
    user_test_state[user_id] = {
        "questions": questions,
        "answers": [],
        "current_index": 0,
        "level": level
    }
    # 发送第一题
    first = questions[0]
    await personality_test.finish(
        f"📋 性格测试开始（共{len(questions)}题）\n\n"
        f"{first['q']}\nA. {first['a']}\nB. {first['b']}\n\n"
        f"请发送 A 或 B 作答。"
    )

# ---------- 消息处理器 ----------
test_answer = on_message(block=False)

@test_answer.handle()
async def handle_answer(event: Event):
    user_id = event.get_user_id()
    if user_id not in user_test_state:
        return
    state = user_test_state[user_id]
    user_text = event.get_message().extract_plain_text().strip().upper()
    if user_text.startswith(("/","性格测试", "心理测试", "MBTI","结束测试","测试结束")):
        return
    if user_text not in ("A", "B"):
        await test_answer.send("❓ 请输入 A 或 B 作为答案。")
        return
    # 记录答案
    current_q = state["questions"][state["current_index"]]
    selected_value = current_q["ia"] if user_text == "A" else current_q["ib"]
    state["answers"].append(selected_value)
    state["current_index"] += 1
    # 判断是否结束
    if state["current_index"] >= len(state["questions"]):
        # 所有题目答完，提交结果
        answers_str = ",".join(state["answers"])
        result = await analyze_answers(answers_str)
        if result:
            output = format_result(result)
        else:
            # API失败，使用本地结果
            output = local_result(state["answers"])
        del user_test_state[user_id]
        await test_answer.finish(f"✨ 测试完成！\n\n{output}")
    else:
        # 发送下一题
        next_q = state["questions"][state["current_index"]]
        await test_answer.finish(
            f"第{state['current_index']+1}题（共{len(state['questions'])}题）\n\n"
            f"{next_q['q']}\nA. {next_q['a']}\nB. {next_q['b']}\n\n"
            f"请发送 A 或 B 作答。"
        )

# ---------- 结束测试命令 ----------
cancel_test = on_command("结束测试", aliases={"测试结束"},block=True)
cancel_text_keyword = on_keyword({"结束测试","测试结束"}, block=True)

@cancel_text_keyword.handle()
@cancel_test.handle()
async def handle_cancel(event: Event):
    user_id = event.get_user_id()
    if user_id in user_test_state:
        del user_test_state[user_id]
        await cancel_test.finish("已取消当前性格测试。")
    else:
        await cancel_test.finish("你当前没有进行中的测试。")