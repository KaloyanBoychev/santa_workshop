"""
Класът Child – едно дете, което е писало на Дядо Коледа.

Основният принцип тук е КАПСУЛАЦИЯТА:
- _age      – възрастта се проверява от setter (между 1 и 14 години);
- __behavior – точките за поведение се променят САМО с add_good_deed()
               и add_bad_deed(); няма setter;
- __wishes   – желанията се добавят САМО с add_wish(), който следи за
               ограничението от 3 желания и за възрастта.

Двете долни черти (__) карат Python да „скрие“ името (name mangling):
child.__behavior отвън дава AttributeError.
"""


class Child:
    MAX_WISHES = 3

    def __init__(self, child_id, name, age, city, behavior=0):
        name = str(name).strip()
        if not name:
            raise ValueError("Името на детето не може да е празно.")
        self.id = child_id
        self.name = name
        self.age = age                  # валидира се от setter-а
        self.city = str(city).strip()
        self.__behavior = behavior      # частен атрибут
        self.__wishes = []              # частен атрибут

    # ---------- Възраст: property + setter с проверка ----------

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value):
        if not 1 <= value <= 14:
            raise ValueError("Възрастта трябва да е между 1 и 14 години.")
        self._age = value

    # ---------- Поведение: само за четене ----------

    @property
    def behavior(self):
        """Точките могат да се четат, но няма setter – само чрез делата."""
        return self.__behavior

    @property
    def is_nice(self):
        """Добро дете е това, което има 0 или повече точки."""
        return self.__behavior >= 0

    def add_good_deed(self):
        self.__behavior += 1

    def add_bad_deed(self):
        self.__behavior -= 1

    # ---------- Желания ----------

    @property
    def wishes(self):
        """Връщаме КОПИЕ на списъка, за да не може да се промени отвън."""
        return list(self.__wishes)

    def add_wish(self, gift):
        """Добавя подарък към желанията, ако правилата позволяват."""
        if len(self.__wishes) >= Child.MAX_WISHES:
            raise ValueError(f"Не може повече от {Child.MAX_WISHES} желания!")
        if self.age < gift.min_age:
            raise ValueError(
                f"„{gift.name}“ е за деца над {gift.min_age} г. "
                f"– {self.name} е само на {self.age}."
            )
        self.__wishes.append(gift)

    def clear_wishes(self):
        """Изтрива всички желания (използва се при ново писмо)."""
        self.__wishes = []

    # ---------- JSON ----------

    def to_dict(self):
        """Желанията се пазят само като списък с id-тата на подаръците."""
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "city": self.city,
            "behavior": self.behavior,
            "wishes": [gift.id for gift in self.__wishes],
        }

    @classmethod
    def from_dict(cls, data, catalog):
        """
        Създава дете от речник, прочетен от JSON.
        catalog е речник {id: подарък}, за да свържем id-тата с обектите.
        """
        child = cls(data["id"], data["name"], data["age"],
                    data.get("city", ""), data.get("behavior", 0))
        for gift_id in data.get("wishes", []):
            gift = catalog.get(gift_id)
            if gift is not None:        # пропускаме изтрити подаръци
                child.add_wish(gift)
        return child

    def __str__(self):
        return f"{self.name} ({self.age} г., {self.city})"
