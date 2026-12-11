"""
Workshop – „мозъкът“ на приложението.

АБСТРАКЦИЯ: контролерите само извикват методи като workshop.add_child()
или workshop.report(), без да знаят КАК се пресмята отчетът или как
се записват данните.

ПОЛИМОРФИЗЪМ: в report() обхождаме подаръци от различни класове и за всеки
извикваме category() и production_time() – Python сам избира правилния метод.
"""

from datetime import date

from models.child import Child
from models.gift import GIFT_TYPES, Coal


class Workshop:
    # Видовете подаръци в каталога – взимат се от речника GIFT_TYPES,
    # така че нов вид (напр. Puzzle) се добавя само на едно място.
    CATEGORIES = tuple(GIFT_TYPES)
    # Видовете, които се броят в отчета (заедно с въглена).
    REPORT_CATEGORIES = CATEGORIES + ("Въглен",)

    def __init__(self, storage):
        self.__storage = storage                    # частен атрибут
        self.children, self.gifts = storage.load()  # зареждаме при старт

    def save(self):
        """Записва всичко във файла. Вика се след всяка промяна."""
        self.__storage.save(self.children, self.gifts)

    # ---------- Търсене ----------

    def find_child(self, child_id):
        """Връща детето с това id или None, ако няма такова."""
        for child in self.children:
            if child.id == child_id:
                return child
        return None

    def find_gift(self, gift_id):
        """Връща подаръка с това id или None, ако няма такъв."""
        for gift in self.gifts:
            if gift.id == gift_id:
                return gift
        return None

    def list_gifts(self, category=None, sort_by_price=False):
        """Каталогът – по желание филтриран по вид и сортиран по цена."""
        gifts = self.gifts
        if category:
            gifts = [gift for gift in gifts if gift.category() == category]
        if sort_by_price:
            gifts = sorted(gifts)       # използва Gift.__lt__ (по цена)
        return gifts

    # ---------- Добавяне ----------

    def add_child(self, name, age, city):
        """Създава ново дете. Child сам проверява името и възрастта."""
        child = Child(self._next_id(self.children), name, age, city)
        self.children.append(child)
        self.save()
        return child

    def add_gift(self, category, name, price, extra):
        """
        Създава нов подарък от дадения вид.
        extra е специфичното поле: min_age, pages или weight_g.
        """
        gift_class = GIFT_TYPES.get(category)
        if gift_class is None:
            raise ValueError("Изберете вид подарък: играчка, книга или сладкиш.")
        gift = gift_class(self._next_id(self.gifts), name, price, extra)
        self.gifts.append(gift)
        self.save()
        return gift

    # ---------- Дела и писма ----------

    def record_deed(self, child, deed_type):
        """Добро дело (+1) или лошо дело (-1)."""
        if deed_type == "good":
            child.add_good_deed()
        elif deed_type == "bad":
            child.add_bad_deed()
        else:
            raise ValueError("Непознат вид дело.")
        self.save()

    def write_letter(self, child, gift_ids):
        """
        Новото писмо заменя старите желания на детето.
        Ако някой подарък не може да бъде добавен (повече от 3 или детето е
        твърде малко), връщаме старите желания и предаваме грешката нагоре.
        Връща броя на желанията след писмото.
        """
        selected = []
        for gift_id in gift_ids:
            gift = self.find_gift(int(gift_id))
            if gift is None:
                raise ValueError("Избраният подарък не съществува.")
            selected.append(gift)

        old_wishes = child.wishes       # копие – property-то връща нов списък
        child.clear_wishes()
        try:
            for gift in selected:
                child.add_wish(gift)    # тук Child проверява правилата
        except ValueError:
            child.clear_wishes()
            for gift in old_wishes:     # връщаме всичко както беше
                child.add_wish(gift)
            raise                       # контролерът ще покаже грешката

        self.save()
        return len(child.wishes)

    # ---------- Отчет ----------

    def gifts_for(self, child):
        """Добрите деца получават желанията си, лошите – въглен."""
        if child.is_nice:
            return child.wishes
        return [Coal()]

    def report(self):
        """Събира всичко, което страницата „Отчет“ показва."""
        deliveries = []         # кое дете какво получава
        all_gifts = []
        for child in self.children:
            child_gifts = self.gifts_for(child)
            deliveries.append({"child": child, "gifts": child_gifts})
            all_gifts.extend(child_gifts)

        # Започваме от 0 за всеки вид, за да се виждат и празните.
        by_category = {category: 0 for category in self.REPORT_CATEGORIES}
        for gift in all_gifts:                  # полиморфизъм:
            category = gift.category()          # всеки клас връща своя вид
            by_category[category] = by_category.get(category, 0) + 1

        total_hours = sum(gift.production_time() for gift in all_gifts)
        total_price = sum(gift.price for gift in all_gifts)

        return {
            "nice": [child for child in self.children if child.is_nice],
            "naughty": [child for child in self.children if not child.is_nice],
            "deliveries": deliveries,
            "total_hours": round(total_hours, 1),
            "total_price": round(total_price, 2),
            "by_category": by_category,
        }

    def summary(self, recent_count=3):
        """Кратка картина на работилницата за началната страница."""
        nice_count = len([child for child in self.children if child.is_nice])
        with_letters = [child for child in self.children if child.wishes]
        return {
            "children": len(self.children),
            "nice": nice_count,
            "naughty": len(self.children) - nice_count,
            "gifts": len(self.gifts),
            "letters": len(with_letters),
            # последните деца с писма – най-новите (с най-голямо id) първи
            "recent_letters": list(reversed(with_letters))[:recent_count],
        }

    # ---------- Помощни ----------

    @staticmethod
    def days_until_christmas(today=None):
        """Колко дни остават до 25 декември (0 – ако е Коледа днес)."""
        if today is None:
            today = date.today()
        christmas = date(today.year, 12, 25)
        if today > christmas:                   # Коледа мина – броим до следващата
            christmas = date(today.year + 1, 12, 25)
        return (christmas - today).days

    @staticmethod
    def _next_id(items):
        """Следващото свободно id: най-голямото досега + 1."""
        return max((item.id for item in items), default=0) + 1
