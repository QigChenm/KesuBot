import random
from nonebot import on_command
from nonebot.adapters.qq import Bot, Event, MessageSegment

# ---------- 表情 ----------
emoji_cmd = on_command("emoji", aliases={"表情"}, block=True)
@emoji_cmd.handle()
async def send_emoji(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 2:
        await emoji_cmd.finish("用法：emoji <id>，例如：emoji 1")
        return
    try:
        eid = str(args[1])
        await emoji_cmd.finish(MessageSegment.emoji(eid))
    except:
        await emoji_cmd.finish("ID 必须是整数")

# ---------- QQ 表情 ----------
face_cmd = on_command("face", aliases={"qq表情"}, block=True)
@face_cmd.handle()
async def send_face(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 2:
        await face_cmd.finish("用法：face <id>，例如：face 14")
        return
    try:
        fid = int(args[1])
        await face_cmd.finish(MessageSegment.face(fid))
    except:
        await face_cmd.finish("ID 必须是整数")

# ---------- 图片（本地文件） ----------
image_cmd = on_command("send_image", aliases={"发图片"}, block=True)
@image_cmd.handle()
async def send_image(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 2:
        await image_cmd.finish("用法：发图片 <文件路径>，例如：发图片 C:/xxx.jpg")
        return
    path = args[1]
    try:
        await image_cmd.finish(MessageSegment.image(path))
    except Exception as e:
        await image_cmd.finish(f"发送失败：{str(e)}")

# ---------- 语音 ----------
record_cmd = on_command("record", aliases={"语音"}, block=True)
@record_cmd.handle()
async def send_record(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 2:
        await record_cmd.finish("用法：语音 <文件路径>，例如：语音 C:/xxx.mp3")
        return
    path = args[1]
    try:
        await record_cmd.finish(MessageSegment.audio(path))
    except Exception as e:
        await record_cmd.finish(f"发送失败：{str(e)}")

# ---------- 短视频 ----------
video_cmd = on_command("video", aliases={"视频"}, block=True)
@video_cmd.handle()
async def send_video(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 2:
        await video_cmd.finish("用法：视频 <文件路径>，例如：视频 C:/xxx.mp4")
        return
    path = args[1]
    try:
        await video_cmd.finish(MessageSegment.video(path))
    except Exception as e:
        await video_cmd.finish(f"发送失败：{str(e)}")

# ---------- @某人 ----------
at_cmd = on_command("at", aliases={"艾特"}, block=True)
@at_cmd.handle()
async def send_at(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 2:
        await at_cmd.finish("用法：at <用户ID>，例如：at 123456789")
        return
    uid = args[1]
    try:
        await at_cmd.finish(MessageSegment.at(int(uid)))
    except:
        await at_cmd.finish("ID 必须是整数")

# ---------- 猜拳 ----------
rps_cmd = on_command("rps", aliases={"猜拳"}, block=True)
@rps_cmd.handle()
async def send_rps():
    await rps_cmd.finish(MessageSegment.rps())

# ---------- 掷骰子 ----------
dice_cmd = on_command("dice", aliases={"掷骰子"}, block=True)
@dice_cmd.handle()
async def send_dice():
    await dice_cmd.finish(MessageSegment.dice())

# ---------- 戳一戳 ----------
shake_cmd = on_command("shake", aliases={"戳一戳"}, block=True)
@shake_cmd.handle()
async def send_shake():
    await shake_cmd.finish(MessageSegment.shake())

# ---------- 匿名发消息 ----------
anonymous_cmd = on_command("anonymous", aliases={"匿名"}, block=True)
@anonymous_cmd.handle()
async def send_anonymous():
    await anonymous_cmd.finish(MessageSegment.anonymous())

# ---------- 链接分享 ----------
share_cmd = on_command("share", aliases={"分享链接"}, block=True)
@share_cmd.handle()
async def send_share(event: Event):
    args = event.get_message().extract_plain_text().strip().split(maxsplit=3)
    if len(args) < 3:
        await share_cmd.finish("用法：分享链接 <url> <标题> [内容] [图片url]")
        return
    url = args[1]
    title = args[2]
    content = args[3] if len(args) > 3 else None
    image_url = args[4] if len(args) > 4 else None
    await share_cmd.finish(MessageSegment.share(url, title, content, image_url))

# ---------- 推荐好友 ----------
contact_user_cmd = on_command("推荐好友", aliases={"分享好友"}, block=True)
@contact_user_cmd.handle()
async def send_contact_user(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 2:
        await contact_user_cmd.finish("用法：推荐好友 <用户ID>")
        return
    uid = int(args[1])
    await contact_user_cmd.finish(MessageSegment.contact_user(uid))

# ---------- 推荐群 ----------
contact_group_cmd = on_command("推荐群", aliases={"分享群"}, block=True)
@contact_group_cmd.handle()
async def send_contact_group(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 2:
        await contact_group_cmd.finish("用法：推荐群 <群号>")
        return
    gid = int(args[1])
    await contact_group_cmd.finish(MessageSegment.contact_group(gid))

# ---------- 位置 ----------
location_cmd = on_command("location", aliases={"位置"}, block=True)
@location_cmd.handle()
async def send_location(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 3:
        await location_cmd.finish("用法：位置 <纬度> <经度> [标题] [内容]")
        return
    lat = float(args[1])
    lng = float(args[2])
    title = args[3] if len(args) > 3 else None
    content = args[4] if len(args) > 4 else None
    await location_cmd.finish(MessageSegment.location(lat, lng, title, content))

# ---------- 音乐 ----------
music_cmd = on_command("music", aliases={"音乐"}, block=True)
@music_cmd.handle()
async def send_music(event: Event):
    args = event.get_message().extract_plain_text().strip().split()
    if len(args) < 3:
        await music_cmd.finish("用法：音乐 <类型> <ID> [风格]  类型: qq / netease / xiami")
        return
    type_ = args[1]
    try:
        mid = int(args[2])
    except:
        await music_cmd.finish("ID 必须是整数")
        return
    style = int(args[3]) if len(args) > 3 else None
    await music_cmd.finish(MessageSegment.music(type_, mid, style))

# ---------- 音乐自定义分享 ----------
music_custom_cmd = on_command("music_custom", aliases={"自定义音乐"}, block=True)
@music_custom_cmd.handle()
async def send_music_custom(event: Event):
    args = event.get_message().extract_plain_text().strip().split(maxsplit=4)
    if len(args) < 3:
        await music_custom_cmd.finish("用法：自定义音乐 <播放url> <音频url> <标题> [内容] [图片url]")
        return
    url = args[1]
    audio_url = args[2]
    title = args[3]
    content = args[4] if len(args) > 4 else None
    image_url = args[5] if len(args) > 5 else None
    await music_custom_cmd.finish(MessageSegment.music_custom(url, audio_url, title, content, image_url))