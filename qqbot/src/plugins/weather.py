import os

import httpx
import json
from nonebot import on_command, on_keyword
from nonebot.adapters.qq import MessageSegment, Event
from nonebot.rule import Rule
from pathlib import Path


def not_command_start() -> Rule:
    async def _not_command_start(event: Event) -> bool:
        msg = event.get_message()
        plain_text = msg.extract_plain_text() if hasattr(msg, 'extract_plain_text') else str(msg)
        return not plain_text.startswith("/")
    return Rule(_not_command_start)

weather_keyword = on_keyword({"今日天气", "天气", "weather", "查天气"}, rule=not_command_start(), block=True)
weather_cmd = on_command("今日天气", aliases={"天气", "weather", "查天气"}, block=True)

CITY_DATA_FILE = Path(__file__).parent.parent.parent / "data" / "weather_cities.json"

def load_user_cities():
    if CITY_DATA_FILE.exists():
        with open(CITY_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_user_cities(data):
    with open(CITY_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

user_cities = load_user_cities()
AMAP_KEY = os.getenv("AMAP_KEY", "")

set_city = on_command("设置城市",aliases={"设置地区","切换城市","切换地区"}, block=True)
set_city_key = on_keyword({"设置城市","设置地区","切换城市","切换地区"},rule=not_command_start(), block=True)

@set_city.handle()
@set_city_key.handle()
async def handle_set_city(event: Event):
    user_id = str(event.get_user_id())
    raw_text = event.get_message().extract_plain_text().strip()

    cmd_words = ["设置城市", "设置地区", "切换城市", "切换地区",
                 "/设置城市", "/设置地区", "/切换城市", "/切换地区"]

    city_name = raw_text
    for cmd in cmd_words:
        if city_name.startswith(cmd):
            city_name = city_name[len(cmd):].strip()
            break  # 只处理第一个匹配的命令词

    if not city_name:
        await set_city.finish(
            "请提供城市或地区名，例如：/设置城市 上海；/设置地区 南京市鼓楼区，后续也可以使用 /切换城市、/切换地区 来更改您的位置")
        return

    async with httpx.AsyncClient() as client:
        params = {
            "key": AMAP_KEY,
            "address": city_name,
            "output": "JSON"
        }
        resp = await client.get("https://restapi.amap.com/v3/geocode/geo", params=params)
        if resp.status_code == 200:
            data = resp.json()
            if data["status"] == "1" and data["geocodes"]:
                city_code = data["geocodes"][0]["adcode"]
                user_cities[user_id] = city_code
                save_user_cities(user_cities)
                await set_city.finish(f"✅ 已将您的位置设置为{city_name}（编码：{city_code}）")
                return
    await set_city.finish(f"❌ 未找到位置“{city_name}”，请检查城市或地区名是否正确。")

async def get_weather_info(city_code: str):
    url = "https://restapi.amap.com/v3/weather/weatherInfo"
    params = {
        "key": AMAP_KEY,
        "city": city_code,
        "extensions": "base",
        "output": "JSON"
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            return None, "网络请求失败，请稍后再试～"
        data = resp.json()
        if data.get("status") != "1":
            return None, f"天气服务返回错误：{data.get('info', '未知错误')}"
        lives = data.get("lives", [])
        if not lives:
            return None, "未获取到天气数据，请稍后再试～"
        info = lives[0]
        city = info.get("city", "未知城市")
        condition = info.get("weather", "未知天气")
        temp = float(info.get("temperature", 0))
        wind = info.get("winddirection", "未知风向") + info.get("windpower", "")
        humidity = info.get("humidity", "未知")
        return (city, condition, temp, wind, humidity), None

def generate_reply(city, condition, temp, wind, humidity):
    if 18 <= temp <= 26:
        temp_feel = "温度适中，气候宜人"
    elif temp < 10:
        temp_feel = "气温较低，请注意保暖"
    elif temp > 30:
        temp_feel = "天气炎热，注意防暑降温"
    elif 10 <= temp < 18:
        temp_feel = "天气微凉，建议添衣"
    else:
        temp_feel = "温度适宜"
    sunny = ["晴", "多云", "晴间多云"]
    cloudy = ["阴", "多云转阴"]
    rainy = ["雨", "小雨", "中雨", "大雨", "暴雨", "雷阵雨"]
    snowy = ["雪", "小雪", "中雪", "大雪", "暴雪"]
    if condition in sunny:
        advice = "☀️ 阳光正好，主人能陪我出去玩玩嘛～"
    elif condition in cloudy:
        advice = "🌥️ 云层较厚，户外活动依然不错嗷～"
    elif condition in rainy:
        advice = "☔️ 有雨，出门记得带伞，我最怕主人受凉了(>~<)"
    elif condition in snowy:
        advice = "❄️ 好耶，可以出门玩雪了！主人快来和我打雪仗！"
    else:
        advice = "天气变化，请关注实时预报嗷。"
    base = f"{city}今日天气：{condition}，{temp}℃。\n{temp_feel}。"
    extra = f"风力：{wind}，湿度：{humidity}%。"
    return f"{base}\n{advice}\n{extra}"

@weather_cmd.handle()
@weather_keyword.handle()
async def send_weather(event: Event):
    user_id = str(event.get_user_id())
    city_code = user_cities.get(user_id)
    if not city_code:
        await weather_keyword.finish("请先设置您所在的城市或地区，例如：/设置城市 上海；/设置地区 南京市鼓楼区，后续也可以使用 /切换城市、/切换地区 来更改您的位置")
        return

    weather_data, error_msg = await get_weather_info(city_code)
    if error_msg:
        await weather_keyword.finish(error_msg)
        return
    city, condition, temp, wind, humidity = weather_data
    reply = generate_reply(city, condition, temp, wind, humidity)
    await weather_keyword.finish(MessageSegment.text(reply))