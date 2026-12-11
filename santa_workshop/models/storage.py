"""
JsonStorage – записва и чете данните от JSON файл.

Капсулация: пътят до файла (__path) и начинът на запис са скрити.
Ако някой ден сменим JSON с база данни, ще променим само този файл –
Workshop, контролерите и шаблоните няма да разберат.
"""

import json
import os

from models.child import Child
from models.gift import GIFT_TYPES


class JsonStorage:

    def __init__(self, path):
        self.__path = path              # частен атрибут

    def save(self, children, gifts):
        """Записва децата и подаръците във файла."""
        data = {
            "gifts": [gift.to_dict() for gift in gifts],
            "children": [child.to_dict() for child in children],
        }
        folder = os.path.dirname(self.__path)
        if folder:
            os.makedirs(folder, exist_ok=True)   # създава data/, ако липсва
        with open(self.__path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def load(self):
        """
        Чете файла и връща (деца, подаръци).
        Ако файлът липсва, е празен или е повреден – връща два празни списъка.
        """
        if not os.path.exists(self.__path):
            return [], []

        try:
            with open(self.__path, encoding="utf-8") as file:
                text = file.read()
            if not text.strip():
                return [], []
            data = json.loads(text)
        except (OSError, json.JSONDecodeError):
            print(f"Внимание: файлът {self.__path} не може да се прочете.")
            return [], []

        # 1) Подаръци: по полето "category" избираме правилния клас.
        gifts = []
        for gift_data in data.get("gifts", []):
            gift_class = GIFT_TYPES.get(gift_data.get("category"))
            if gift_class is not None:
                gifts.append(gift_class.from_dict(gift_data))

        # 2) Деца: свързваме id-тата на желанията с обектите от каталога.
        catalog = {gift.id: gift for gift in gifts}
        children = [Child.from_dict(child_data, catalog)
                    for child_data in data.get("children", [])]

        return children, gifts
