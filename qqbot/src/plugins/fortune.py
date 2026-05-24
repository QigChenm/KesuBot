import asyncio
import random
import os
import httpx
import hashlib
from datetime import date
from pathlib import Path
from io import BytesIO
from nonebot import on_command,on_keyword
from nonebot.rule import Rule
from nonebot.adapters.qq import Bot, Event, MessageSegment
from PIL import Image, ImageDraw, ImageFont

async def delayed_unlink(path: Path):
    await asyncio.sleep(30)
    try:
        if path.exists():
            path.unlink()
    except Exception:
        pass

def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

# ---------- 配置 ----------
fortune_list = [
    {"grade": "大吉", "desc": "诸事顺遂，心想事成", "lucky": "90%"},
    {"grade": "中吉", "desc": "官运亨通，稳中有升，贵人相助，前途光明", "lucky": "80%"},
    {"grade": "小吉", "desc": "小有收获，心情愉悦", "lucky": "70%"},
    {"grade": "末吉", "desc": "平淡无奇，宜守不宜攻", "lucky": "60%"},
    {"grade": "平", "desc": "平平淡淡，无喜无忧", "lucky": "50%"},
    {"grade": "小凶", "desc": "宜谨慎行事，避免冲突", "lucky": "40%"},
]

BACKGROUND_API = "https://api.yppp.net/pe.php?return=json"

SAVE_DIR = Path(__file__).parent.parent.parent / "data" / "daily_fortune"
SAVE_DIR.mkdir(parents=True, exist_ok=True)

if not os.path.exists(FONT_PATH):

def get_today_fortune(user_id: str):
    day_hash = date.today().toordinal()
    combined = f"{day_hash}_{user_id}"
    seed = int(hashlib.md5(combined.encode()).hexdigest(), 16) % (2**32)
    random.seed(seed)

    fortune = random.choice(fortune_list)
    lucky_color = random.choice(["红色", "蓝色", "绿色", "黄色", "紫色", "青色"])
    lucky_number = random.randint(1, 9)
    suggestions = ["职场发展", "建立人脉", "学习新技能", "投资理财", "运动健身", "休息放松"]
    random.shuffle(suggestions)
    suggestion_text = "、".join(suggestions[:3])
    return {
        "grade": fortune["grade"],
        "desc": fortune["desc"],
        "lucky": fortune["lucky"],
        "lucky_color": lucky_color,
        "lucky_number": lucky_number,
        "suggestion": suggestion_text,
    }

async def download_background_image() -> Image.Image:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    async with httpx.AsyncClient() as client:
        # 1. 请求 JSON
        resp = await client.get(BACKGROUND_API, headers=headers, timeout=10)
        if resp.status_code != 200:
            raise Exception(f"API 请求失败: {resp.status_code}")
        data = resp.json()
        if data.get("code") != "200":
            raise Exception(f"API 返回错误: {data.get('code')}")
        img_url = data.get("acgurl")
        if not img_url:
            raise Exception("未获取到图片链接")

        # 2. 下载图片
        img_resp = await client.get(img_url, headers=headers, follow_redirects=True, timeout=15)
        if img_resp.status_code != 200:
            raise Exception(f"下载图片失败: {img_resp.status_code}")
        img = Image.open(BytesIO(img_resp.content))
        return img

# 运势等级对应的颜色（RGB）
GRADE_COLORS = {
    "大吉": (255, 215, 0),   # 金色
    "中吉": (255, 140, 0),   # 橙色
    "小吉": (100, 200, 100), # 浅绿
    "末吉": (100, 150, 200), # 浅蓝
    "平":   (180, 180, 180), # 灰色
    "小凶": (200, 80, 80),   # 暗红
}

def create_fortune_image(fortune_data, background_img) -> BytesIO:
    """在背景图左下角绘制运势文本，返回 BytesIO 对象"""
    bg = background_img.convert("RGB")
    width = 800
    ratio = width / bg.width
    height = int(bg.height * ratio)
    bg = bg.resize((width, height), Image.LANCZOS)
    draw = ImageDraw.Draw(bg)

    # 加载字体
    try:
        title_font = ImageFont.truetype(FONT_PATH, 75) if FONT_PATH else ImageFont.load_default()
        text_font = ImageFont.truetype(FONT_PATH, 28) if FONT_PATH else ImageFont.load_default()
        small_font = ImageFont.truetype(FONT_PATH, 22) if FONT_PATH else ImageFont.load_default()
    except:
        title_font = text_font = small_font = ImageFont.load_default()

    grade = fortune_data["grade"]
    desc = fortune_data["desc"]
    lucky = fortune_data["lucky"]
    lucky_color = fortune_data["lucky_color"]
    lucky_number = fortune_data["lucky_number"]
    suggestion = fortune_data["suggestion"]
    today_str = date.today().strftime('%Y年%m月%d日')

    grade_color = GRADE_COLORS.get(grade, (255, 255, 255))

    left_margin = 40
    bottom_margin = 40
    line_heights = [100, 50, 60, 50, 50, 50, 50, 40]  # 标题、日期、描述、幸运指数、幸运色、幸运数字、适合事项、底部提示
    total_height = sum(line_heights)
    start_y = height - bottom_margin - total_height

    max_width = 0
    for text in [
        f"🏮 {grade} 🏮",
        f"日期：{today_str}",
        f"「{desc}」",
        f"幸运指数：{lucky}",
        f"幸运色：{lucky_color}",
        f"幸运数字：{lucky_number}",
        f"今天适合：{suggestion}",
        "仅供娱乐·相信科学·请勿迷信"
    ]:
        bbox = draw.textbbox((0, 0), text, font=text_font)
        width = bbox[2] - bbox[0]
        if width > max_width:
            max_width = width
    bg_width = max_width + 80
    bg_height = total_height + 40
    overlay = Image.new('RGBA', (bg_width, bg_height), (0, 0, 0, 100))
    bg.paste(overlay, (left_margin - 20, start_y - 20), overlay)

    current_y = start_y

    draw.text((left_margin, current_y), f"{grade} ", font=title_font, fill=grade_color)
    current_y += line_heights[0]

    draw.text((left_margin, current_y), f"日期：{today_str}", font=text_font, fill=(255, 255, 255))
    current_y += line_heights[1]

    draw.text((left_margin, current_y), f"「{desc}」", font=text_font, fill=(255, 255, 255))
    current_y += line_heights[2]

    draw.text((left_margin, current_y), f"幸运指数：{lucky}", font=text_font, fill=(255, 255, 255))
    current_y += line_heights[3]

    draw.text((left_margin, current_y), f"幸运色：{lucky_color}", font=text_font, fill=(255, 255, 255))
    current_y += line_heights[4]

    draw.text((left_margin, current_y), f"幸运数字：{lucky_number}", font=text_font, fill=(255, 255, 255))
    current_y += line_heights[5]

    draw.text((left_margin, current_y), f"今天适合：{suggestion}", font=text_font, fill=(255, 255, 255))
    current_y += line_heights[6]

    draw.text((left_margin, current_y), "仅供娱乐·相信科学·请勿迷信", font=small_font, fill=(200, 200, 200))

    img_bytes = BytesIO()
    bg.save(img_bytes, format="JPEG", quality=85)
    img_bytes.seek(0)
    return img_bytes

daily_fortune_cmd = on_command("今日运势", aliases={"运势","运气","看运气"},block=True)

daily_fortune_keyword = on_keyword({"今日运势", "运势","运气","看运气"}, rule=not_command_start(), block=True)

@daily_fortune_keyword.handle()
@daily_fortune_cmd.handle()
async def handle_fortune(bot: Bot, event: Event):
    user_id = event.get_user_id()
    fortune = get_today_fortune(user_id)
    try:
        bg_img = await download_background_image()
        img_bytes = create_fortune_image(fortune, bg_img)
        today_str = date.today().strftime('%Y%m%d')
        filename = f"{today_str}_{user_id}.jpg"
        file_path = SAVE_DIR / filename
        with open(file_path, "wb") as f:
            f.write(img_bytes.getvalue())

        asyncio.create_task(delayed_unlink(file_path))

        try:
            await daily_fortune_cmd.finish(MessageSegment.file_image(file_path))
            return
        except Exception as e:
            print(f"直接发送本地文件成功: {e}")
            raise
    except Exception as e:
        print(f"生成运势图片成功: {e}")