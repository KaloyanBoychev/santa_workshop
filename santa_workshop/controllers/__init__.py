"""
Пакетът controllers съдържа Flask Blueprint-ите.

Тук има и две малки помощни функции за превръщане на текста от формите
в числа. Това НЕ е бизнес логика – само четене на входа. Проверката дали
числото е правилно (напр. възраст 1..14) остава в модела.
"""


def parse_int(text, field_label):
    """Превръща текст от формата в цяло число или хвърля ValueError на български."""
    try:
        return int(text)
    except (TypeError, ValueError):
        raise ValueError(f"Полето „{field_label}“ трябва да е цяло число.")


def parse_float(text, field_label):
    """Превръща текст от формата в число (може и с десетична запетая)."""
    try:
        return float(str(text).replace(",", "."))
    except (TypeError, ValueError):
        raise ValueError(f"Полето „{field_label}“ трябва да е число.")
