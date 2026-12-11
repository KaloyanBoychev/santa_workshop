"""
Проверка на моделите БЕЗ Flask.

Стартиране:  python test_models.py

1) Първо се отпечатва кратка демонстрация с print().
2) След това се пускат автоматичните тестове (модул unittest).
Тестовете пишат в ВРЕМЕНЕН файл, така че data/workshop.json не се променя.
"""

import os
import tempfile
import unittest
from datetime import date

from models.child import Child
from models.gift import Book, Coal, Gift, Sweet, Toy
from models.storage import JsonStorage
from models.workshop import Workshop


def make_temp_workshop(folder):
    """Нова празна работилница, която пише във временна папка."""
    return Workshop(JsonStorage(os.path.join(folder, "test.json")))


class AbstractionTests(unittest.TestCase):

    def test_gift_is_abstract(self):
        """Абстракция: Gift(...) хвърля TypeError"""
        with self.assertRaises(TypeError):
            Gift(1, "Нещо", 5)

    def test_workshop_hides_report_logic(self):
        """Абстракция: report() връща готов речник с всички данни"""
        with tempfile.TemporaryDirectory() as folder:
            report = make_temp_workshop(folder).report()
        for key in ("nice", "naughty", "deliveries", "total_hours",
                    "total_price", "by_category"):
            self.assertIn(key, report)


class EncapsulationTests(unittest.TestCase):

    def test_price_cannot_be_negative(self):
        """Капсулация: отрицателна цена -> ValueError (и в конструктора, и в setter-а)"""
        with self.assertRaises(ValueError):
            Toy(1, "Мече", -5, 3)
        toy = Toy(1, "Мече", 10, 3)
        with self.assertRaises(ValueError):
            toy.price = -1
        self.assertEqual(toy.price, 10)     # старата цена остава

    def test_price_is_private(self):
        """Капсулация: gift.__price не е достъпно отвън"""
        toy = Toy(1, "Мече", 10, 3)
        with self.assertRaises(AttributeError):
            getattr(toy, "__price")     # отвън името е скрито (name mangling)

    def test_age_must_be_between_1_and_14(self):
        """Капсулация: възраст 0 или 15 -> ValueError"""
        with self.assertRaises(ValueError):
            Child(1, "Ани", 0, "Бургас")
        with self.assertRaises(ValueError):
            Child(1, "Ани", 15, "Бургас")
        child = Child(1, "Ани", 7, "Бургас")
        with self.assertRaises(ValueError):
            child.age = 20

    def test_empty_name(self):
        """Валидация: празно име на дете -> ValueError"""
        with self.assertRaises(ValueError):
            Child(1, "   ", 7, "Бургас")

    def test_behavior_has_no_setter(self):
        """Капсулация: behavior се мени само с add_good_deed/add_bad_deed"""
        child = Child(1, "Ани", 7, "Бургас")
        with self.assertRaises(AttributeError):
            child.behavior = 100
        child.add_good_deed()
        child.add_good_deed()
        child.add_bad_deed()
        self.assertEqual(child.behavior, 1)

    def test_is_nice(self):
        """is_nice е True при 0 точки и False при -1"""
        child = Child(1, "Ани", 7, "Бургас")
        self.assertTrue(child.is_nice)
        child.add_bad_deed()
        self.assertFalse(child.is_nice)

    def test_max_three_wishes(self):
        """Капсулация: 4-то желание -> ValueError"""
        child = Child(1, "Ани", 7, "Бургас")
        for number in range(3):
            child.add_wish(Sweet(number + 1, "Бонбони", 2, 100))
        with self.assertRaises(ValueError):
            child.add_wish(Sweet(9, "Още бонбони", 2, 100))
        self.assertEqual(len(child.wishes), 3)

    def test_min_age(self):
        """Капсулация: играчка за по-големи деца -> ValueError"""
        child = Child(1, "Ани", 5, "Бургас")
        with self.assertRaises(ValueError):
            child.add_wish(Toy(1, "Телескоп", 80, 10))
        self.assertEqual(child.wishes, [])

    def test_wishes_returns_copy(self):
        """Капсулация: промяна на child.wishes не променя детето"""
        child = Child(1, "Ани", 7, "Бургас")
        child.wishes.append(Sweet(1, "Бонбони", 2, 100))
        self.assertEqual(child.wishes, [])


class InheritanceTests(unittest.TestCase):

    def test_subclasses(self):
        """Наследяване: Toy, Book, Sweet и Coal са Gift"""
        gifts = [Toy(1, "А", 1, 3), Book(2, "Б", 1, 50),
                 Sweet(3, "В", 1, 100), Coal()]
        for gift in gifts:
            self.assertIsInstance(gift, Gift)

    def test_to_dict_uses_super(self):
        """Наследяване: to_dict() има общите полета + собственото поле"""
        data = Book(5, "Малкият принц", 12, 96).to_dict()
        self.assertEqual(data, {"id": 5, "category": "Книга",
                                "name": "Малкият принц", "price": 12,
                                "pages": 96})

    def test_from_dict_round_trip(self):
        """from_dict(to_dict()) създава еднакъв подарък"""
        toy = Toy(7, "Конче", 24.9, 3)
        copy = Toy.from_dict(toy.to_dict())
        self.assertEqual(copy.to_dict(), toy.to_dict())

    def test_coal(self):
        """Въгленът има id 0 и цена 0"""
        coal = Coal()
        self.assertEqual((coal.id, coal.name, coal.price), (0, "Въглен", 0))


class PolymorphismTests(unittest.TestCase):

    def test_same_call_different_result(self):
        """Полиморфизъм: category() и production_time() за смесен списък"""
        gifts = [Toy(1, "Кола", 45, 6), Book(2, "Роман", 18, 320),
                 Sweet(3, "Меденки", 6, 350), Coal()]
        categories = [gift.category() for gift in gifts]
        hours = [gift.production_time() for gift in gifts]
        self.assertEqual(categories, ["Играчка", "Книга", "Сладкиш", "Въглен"])
        self.assertEqual(hours, [3, 4, 0.5, 0.1])

    def test_str_and_describe(self):
        """Полиморфизъм: str(gift) == gift.describe()"""
        book = Book(2, "Роман", 18, 250)
        self.assertEqual(str(book), book.describe())
        self.assertIn("Книга", str(book))
        self.assertIn("3 ч.", str(book))         # 1 + 250 // 100 = 3

    def test_sort_by_price(self):
        """__lt__: sorted() подрежда подаръците по цена"""
        gifts = [Toy(1, "Скъпо", 90, 3), Sweet(2, "Евтино", 2, 100),
                 Book(3, "Средно", 15, 100)]
        names = [gift.name for gift in sorted(gifts)]
        self.assertEqual(names, ["Евтино", "Средно", "Скъпо"])


class StorageTests(unittest.TestCase):

    def test_missing_and_empty_file(self):
        """JSON: липсващ или празен файл -> два празни списъка"""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "missing.json")
            self.assertEqual(JsonStorage(path).load(), ([], []))
            with open(path, "w", encoding="utf-8") as file:
                file.write("")
            self.assertEqual(JsonStorage(path).load(), ([], []))

    def test_save_and_load(self):
        """JSON: записаните деца и подаръци се зареждат обратно"""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "data", "test.json")
            toy = Toy(1, "Конче", 24.9, 3)
            book = Book(2, "Приказки", 9.9, 150)
            child = Child(1, "Мария", 7, "Бургас", behavior=-2)
            child.add_wish(toy)
            child.add_wish(book)
            JsonStorage(path).save([child], [toy, book])

            children, gifts = JsonStorage(path).load()

        self.assertEqual([gift.describe() for gift in gifts],
                         [toy.describe(), book.describe()])
        loaded = children[0]
        self.assertEqual((loaded.name, loaded.age, loaded.behavior),
                         ("Мария", 7, -2))
        # желанията са свързани със СЪЩИТЕ обекти от каталога
        self.assertIs(loaded.wishes[0], gifts[0])
        self.assertIs(loaded.wishes[1], gifts[1])


class WorkshopTests(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.workshop = make_temp_workshop(self.folder.name)
        self.toy = self.workshop.add_gift("Играчка", "Телескоп", 80, 10)
        self.book = self.workshop.add_gift("Книга", "Роман", 20, 320)
        self.sweet = self.workshop.add_gift("Сладкиш", "Меденки", 5, 300)

    def tearDown(self):
        self.folder.cleanup()

    def test_add_and_find(self):
        """Workshop: add_child() дава ново id, find_child() го намира"""
        child = self.workshop.add_child("Иван", 10, "Пловдив")
        self.assertEqual(child.id, 1)
        self.assertIs(self.workshop.find_child(1), child)
        self.assertIsNone(self.workshop.find_child(99))

    def test_unknown_gift_type(self):
        """Workshop: непознат вид подарък -> ValueError"""
        with self.assertRaises(ValueError):
            self.workshop.add_gift("Пъзел", "Нещо", 5, 1)

    def test_filter_by_category(self):
        """Workshop: list_gifts('Книга') връща само книги"""
        self.assertEqual(self.workshop.list_gifts("Книга"), [self.book])

    def test_letter_keeps_old_wishes_on_error(self):
        """Писмо: при грешка старите желания остават непроменени"""
        child = self.workshop.add_child("Ани", 6, "Варна")
        self.workshop.write_letter(child, [self.book.id])
        with self.assertRaises(ValueError):           # телескопът е от 10 г.
            self.workshop.write_letter(child, [self.sweet.id, self.toy.id])
        self.assertEqual(child.wishes, [self.book])

    def test_report(self):
        """Отчет: добрите получават желанията, лошите – въглен"""
        nice = self.workshop.add_child("Иван", 12, "Пловдив")
        naughty = self.workshop.add_child("Гошо", 9, "София")
        self.workshop.write_letter(nice, [self.toy.id, self.book.id])
        self.workshop.write_letter(naughty, [self.sweet.id])
        self.workshop.record_deed(naughty, "bad")

        report = self.workshop.report()
        self.assertEqual(report["nice"], [nice])
        self.assertEqual(report["naughty"], [naughty])
        self.assertEqual(report["by_category"],
                         {"Играчка": 1, "Книга": 1, "Сладкиш": 0, "Въглен": 1})
        self.assertEqual(report["total_hours"], 3 + 4 + 0.1)
        self.assertEqual(report["total_price"], 100)

    def test_changes_are_saved(self):
        """Запис: след промяна нова работилница чете същите данни"""
        child = self.workshop.add_child("Иван", 10, "Пловдив")
        self.workshop.record_deed(child, "good")
        again = make_temp_workshop(self.folder.name)
        self.assertEqual(again.find_child(child.id).behavior, 1)
        self.assertEqual(len(again.gifts), 3)

    def test_summary(self):
        """Обобщение: брои децата, писмата и подаръците"""
        first = self.workshop.add_child("Иван", 12, "Пловдив")
        second = self.workshop.add_child("Ани", 6, "Варна")
        self.workshop.add_child("Гошо", 9, "София")
        self.workshop.write_letter(first, [self.book.id])
        self.workshop.write_letter(second, [self.sweet.id])
        self.workshop.record_deed(second, "bad")

        summary = self.workshop.summary()
        self.assertEqual((summary["children"], summary["nice"],
                          summary["naughty"], summary["gifts"],
                          summary["letters"]), (3, 2, 1, 3, 2))
        self.assertEqual(summary["recent_letters"], [second, first])

    def test_days_until_christmas(self):
        """Обратно броене до Коледа"""
        self.assertEqual(Workshop.days_until_christmas(date(2026, 12, 10)), 15)
        self.assertEqual(Workshop.days_until_christmas(date(2026, 12, 25)), 0)
        self.assertEqual(Workshop.days_until_christmas(date(2026, 12, 26)), 364)


def demo():
    """Кратка демонстрация с print() – както в етап 1 от заданието."""
    print("=== Демонстрация на моделите ===")
    gifts = [Toy(1, "Дървено конче", 24.9, 3),
             Book(2, "Малкият принц", 12, 96),
             Sweet(3, "Меденки", 6, 350),
             Coal()]
    for gift in gifts:              # полиморфизъм – един и същ print, различен текст
        print("  ", gift)

    child = Child(1, "Мария", 7, "Бургас")
    child.add_wish(gifts[0])
    child.add_good_deed()
    print("  ", child, "| точки:", child.behavior, "| добро дете:", child.is_nice)
    try:
        Gift(1, "Нещо", 5)
    except TypeError as error:
        print("   Gift(...) ->", type(error).__name__, "(абстрактен клас)")
    print()


if __name__ == "__main__":
    demo()
    unittest.main(verbosity=2)
