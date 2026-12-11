"""
Подаръците в работилницата.

Тук се виждат три от принципите на ООП:
- Абстракция:  Gift е абстрактен клас – от него не може да се създаде обект.
- Наследяване: Toy, Book, Sweet и Coal наследяват Gift и използват super().
- Полиморфизъм: всеки клас има своя версия на category() и production_time().

Капсулацията е в частния атрибут __price (цената), до който се стига
само през @property и setter с проверка.
"""

from abc import ABC, abstractmethod


class Gift(ABC):
    """Общ (абстрактен) шаблон за всеки подарък."""

    # Минимална възраст по подразбиране – всеки подарък е за всички деца.
    # Класът Toy я променя за всеки свой обект.
    min_age = 0

    def __init__(self, gift_id, name, price):
        name = str(name).strip()
        if not name:
            raise ValueError("Името на подаръка не може да е празно.")
        self.id = gift_id
        self.name = name
        self.price = price          # минава през setter-а по-долу

    # ---------- Капсулация: цената е частна ----------

    @property
    def price(self):
        """Цената може да се чете отвън, но не и да се променя директно."""
        return self.__price

    @price.setter
    def price(self, value):
        """Записва цената само ако е коректна."""
        if value < 0:
            raise ValueError("Цената не може да е отрицателна.")
        self.__price = value

    # ---------- Абстракция: всеки наследник ТРЯБВА да ги има ----------

    @abstractmethod
    def category(self):
        """Връща вида на подаръка като текст."""

    @abstractmethod
    def production_time(self):
        """Колко часа е нужно на елфите да го изработят."""

    # ---------- Общи методи за всички подаръци ----------

    def describe(self):
        """Кратко описание. Наследниците го допълват със super()."""
        return f"{self.name} ({self.category()}) – {self.production_time()} ч."

    def to_dict(self):
        """Превръща подаръка в речник, който може да се запише в JSON."""
        return {
            "id": self.id,
            "category": self.category(),   # полиморфизъм: всеки клас връща своя вид
            "name": self.name,
            "price": self.price,
        }

    def __str__(self):
        """print(gift) показва описанието на подаръка."""
        return self.describe()

    def __lt__(self, other):
        """Позволява sorted(gifts) – подаръците се подреждат по цена."""
        return self.price < other.price


class Toy(Gift):
    """Играчка – има минимална възраст."""

    def __init__(self, gift_id, name, price, min_age):
        super().__init__(gift_id, name, price)     # общите полета от Gift
        if not 0 <= min_age <= 14:
            raise ValueError("Минималната възраст трябва да е между 0 и 14 години.")
        self.min_age = min_age

    def category(self):
        return "Играчка"

    def production_time(self):
        return 3

    def describe(self):
        return super().describe() + f", от {self.min_age} г."

    def to_dict(self):
        data = super().to_dict()                   # общите полета от Gift
        data["min_age"] = self.min_age
        return data

    @classmethod
    def from_dict(cls, data):
        """Създава играчка от речник, прочетен от JSON."""
        return cls(data["id"], data["name"], data["price"], data["min_age"])


class Book(Gift):
    """Книга – времето за изработка зависи от броя страници."""

    def __init__(self, gift_id, name, price, pages):
        super().__init__(gift_id, name, price)
        if pages <= 0:
            raise ValueError("Книгата трябва да има поне 1 страница.")
        self.pages = pages

    def category(self):
        return "Книга"

    def production_time(self):
        return 1 + self.pages // 100

    def describe(self):
        return super().describe() + f", {self.pages} стр."

    def to_dict(self):
        data = super().to_dict()
        data["pages"] = self.pages
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["name"], data["price"], data["pages"])


class Sweet(Gift):
    """Сладкиш – има тегло в грамове."""

    def __init__(self, gift_id, name, price, weight_g):
        super().__init__(gift_id, name, price)
        if weight_g <= 0:
            raise ValueError("Теглото на сладкиша трябва да е по-голямо от 0.")
        self.weight_g = weight_g

    def category(self):
        return "Сладкиш"

    def production_time(self):
        return 0.5

    def describe(self):
        return super().describe() + f", {self.weight_g} гр."

    def to_dict(self):
        data = super().to_dict()
        data["weight_g"] = self.weight_g
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["name"], data["price"], data["weight_g"])


class Coal(Gift):
    """Въглен – „подаръкът“ за лошите деца. Не се пази в каталога."""

    def __init__(self):
        super().__init__(0, "Въглен", 0)

    def category(self):
        return "Въглен"

    def production_time(self):
        return 0.1


# Речник, който свързва вида (текст от JSON или от формата) с класа.
# Така не ни трябват проверки от типа if category == "Играчка": ...
GIFT_TYPES = {
    "Играчка": Toy,
    "Книга": Book,
    "Сладкиш": Sweet,
}
