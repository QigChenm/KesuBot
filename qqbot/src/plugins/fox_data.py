import json
import os
import random
from pathlib import Path
from datetime import date
from typing import Dict, List, Optional

DATA_DIR = Path(__file__).parent.parent / "data" / "fox_game"
DATA_DIR.mkdir(parents=True, exist_ok=True)
USER_DATA_FILE = DATA_DIR / "users.json"
FOX_SPECIES_FILE = DATA_DIR / "fox_species.json"

INITIAL_SPECIES = [
    {"id": 1, "name": "赤狐", "rarity": 3, "image": "https://example.com/fox1.jpg", "desc": "火红的毛发，热情似火。"},
    {"id": 2, "name": "银狐", "rarity": 4, "image": "https://example.com/fox2.jpg", "desc": "银白皮毛，高贵冷艳。"},
    {"id": 3, "name": "北极狐", "rarity": 5, "image": "https://example.com/fox3.jpg", "desc": "雪域精灵，稀有存在。"},
]


def generate_full_species():
    species = []
    for i in range(1, 101):
        if i <= 80:
            rarity = 3
        elif i <= 99:
            rarity = 4
        else:
            rarity = 5
        name = f"狐狸{i}"
        image = f"https://example.com/fox_{i}.jpg"
        desc = f"这是{i}号狐狸。"
        species.append({"id": i, "name": name, "rarity": rarity, "image": image, "desc": desc})
    return species


def load_species():
    if not FOX_SPECIES_FILE.exists():
        species = generate_full_species()
        with open(FOX_SPECIES_FILE, "w", encoding="utf-8") as f:
            json.dump(species, f, ensure_ascii=False, indent=2)
    else:
        with open(FOX_SPECIES_FILE, "r", encoding="utf-8") as f:
            species = json.load(f)
    return species


def load_users():
    if not USER_DATA_FILE.exists():
        return {}
    with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


class User:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.fox = None
        self.gold = 100
        self.items = {"food": 0, "toy": 0, "book": 0}
        self.pokedex = []
        self.last_daily = ""
        # 新增体力字段
        self.stamina = 100
        self.max_stamina = 100
        self.last_stamina_reset = ""   # 上次重置日期，格式 YYYY-MM-DD

    def to_dict(self):
        return {
            "fox": self.fox,
            "gold": self.gold,
            "items": self.items,
            "pokedex": self.pokedex,
            "last_daily": self.last_daily,
            "stamina": self.stamina,
            "max_stamina": self.max_stamina,
            "last_stamina_reset": self.last_stamina_reset,
        }

    @classmethod
    def from_dict(cls, user_id: str, data: dict):
        u = cls(user_id)
        u.fox = data.get("fox")
        u.gold = data.get("gold", 100)
        u.items = data.get("items", {"food": 0, "toy": 0, "book": 0})
        u.pokedex = data.get("pokedex", [])
        u.last_daily = data.get("last_daily", "")
        u.stamina = data.get("stamina", 100)
        u.max_stamina = data.get("max_stamina", 100)
        u.last_stamina_reset = data.get("last_stamina_reset", "")
        return u

    def update_max_stamina(self):
        if self.fox:
            level = self.fox["level"]
            self.max_stamina = 100 + (level - 1) * 5
        else:
            self.max_stamina = 100
        if self.stamina > self.max_stamina:
            self.stamina = self.max_stamina

def get_user(user_id: str) -> User:
    users = load_users()
    if user_id not in users:
        user = User(user_id)
        users[user_id] = user.to_dict()
        save_users(users)
        return user
    else:
        return User.from_dict(user_id, users[user_id])

def update_user(user: User):
    users = load_users()
    users[user.user_id] = user.to_dict()
    save_users(users)

def reset_stamina_if_needed(user: User):
    today = date.today().isoformat()
    if user.last_stamina_reset != today:
        user.stamina = user.max_stamina
        user.last_stamina_reset = today
        update_user(user)

def get_quick_ops():
    return "\n\n🔽 快捷操作：\n「喂食」 「玩耍」 「学习」 「商店」 「挖矿」 「钓鱼」 「伐木」 「种植」"