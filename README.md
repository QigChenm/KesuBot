# KesuBot – 多功能可爱QQ机器人

[![NoneBot](https://img.shields.io/badge/NoneBot-2.0+-green.svg)](https://nonebot.dev/)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**KesuBot** 是一个基于 NoneBot2 开发的 QQ 机器人，集成了 AI 聊天、天气查询、每日运势、摄影美图、狐狸养成游戏、语音合成、角色模拟等丰富功能。拥有可爱的交互风格，支持私聊与群聊（部分功能仅限私聊）。

## 功能一览

| 分类 | 功能 | 触发示例 | 说明 |
|------|------|----------|------|
| 🧠 AI聊天 | 智能对话 + 兴趣学习 | `启动AI聊天` | 基于 DeepSeek 模型，可设置兴趣，仅私聊 |
| ☁️ 天气 | 实时天气 + 建议 | `天气` / `设置城市 南京` | 使用高德API，支持用户自定义城市 |
| 🌸 今日运势 | 每日运势图片 | `今日运势` | 随机背景图 + 运势签文，按用户固定 |
| 📸 摄影美图 | 随机美图 | `摄影` / `美照` | 从 API 获取高质量摄影图 |
| 🎲 狐狸养成 | 养成游戏 | `狐狸` / `狐仙居` | 抽狐狸、喂食、升级、图鉴收集 |
| 🎤 语音生成 | 文字转语音 | `语音生成 你好` | 使用讯飞 TTS 接口，输出 MP3 |
| 👥 角色模拟 | 与AI角色对话 | `创建角色 星巴` / `对话 星巴` | 基于讯飞角色模拟 API，支持自定义人格 |
| 🃏 星座运势 | 今日星座运势 | `星座运势 白羊座` | 聚合数据接口 |
| 📝 性格测试 | 多题性格分析 | `性格测试` | 聚合数据接口（12题高级版） |
| 😂 笑话大全 | 随机笑话 | `笑话` | 聚合数据接口 |
| 🔄 成语接龙 | 互动成语游戏 | `成语接龙` | 聚合数据接口 |
| 🔠 字体转换 | 简繁/火星文 | `转换 火星文 你好` | 聚合数据接口 |
| 📱 朋友圈文案 | 走心文案 | `朋友圈文案` | 聚合数据接口 |
| 🔮 其他 | 数独、摸摸狐狸等 | `数独` / `摸摸狐狸` | 趣味小功能 |

> 💡 大部分功能支持纯文字触发（无需 `/` 前缀），详细请发送 `菜单` 或 `功能`。

## 快速开始

### 1. 环境要求
- Python 3.9+
- pip / poetry
- 可选：Docker（用于沙箱安全执行）

### 2. 克隆项目
```bash
git clone https://github.com/你的用户名/KesuBot.git
cd KesuBot
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
# 或使用 poetry
poetry install
```



### 4. 配置环境变量

复制 `.env.example` 为 `.env`，并填写你的 API 密钥：

```bash
cp .env.example .env
```



然后用文本编辑器打开 `.env`，填入各项密钥（DeepSeek、讯飞、高德、聚合数据等）。

### 5. 运行机器人

```bash
python qqbot/bot.py
# 或使用 nb-cli
nb run
```



## 主要依赖

- [NoneBot2](https://nonebot.dev/) – 机器人框架
- [nonebot-adapter-qq](https://github.com/nonebot/adapter-qq) – QQ官方适配器
- [Pillow](https://python-pillow.org/) – 图片合成（今日运势）
- [httpx](https://www.python-httpx.org/) – 异步HTTP客户端
- [websocket-client](https://pypi.org/project/websocket-client/) – WebSocket支持（语音/角色模拟）
- [DeepSeek API](https://platform.deepseek.com/) – AI聊天模型
- 讯飞开放平台 – 语音合成、角色模拟
- 聚合数据 – 星座、笑话、成语等
- 高德地图API – 天气与地理编码

## 贡献

欢迎提交 Issue 和 Pull Request。请确保代码风格符合 PEP8，并为新功能添加简要说明。

## 许可证

本项目采用 [MIT 许可证](https://license/)。

## 联系

- 作者：青丞
- 邮箱：2054907845@qq.com
- QQ机器人：`102817300`

> ⚠️ 注意：本机器人仅供学习交流，请遵守相关法律法规，不要滥用 API。