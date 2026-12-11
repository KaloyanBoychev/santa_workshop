# 🎅 Работилницата на Дядо Коледа

Уеб приложение на **Python + Flask**, направено по архитектурата **MVC** и с
четирите принципа на **ООП**. Коледен проект – ЦВП, група 3.

**Автор(и):** _[Име Фамилия]_, 11 клас, ПГКПИ
**Технологии:** Python 3.10+, Flask 3, Jinja2, HTML, CSS, JSON (без база данни,
без външни библиотеки и без интернет)

---

## 🚀 Как се стартира

```bash
pip install flask          # ако Flask още не е инсталиран
cd santa_workshop
python app.py
```

След това отворете в браузъра: **http://127.0.0.1:5000**

Проверка на моделите без браузър (не променя `data/workshop.json`):

```bash
python test_models.py
```

---

## 📁 Структура на папките

```
santa_workshop/
├── app.py                    # създава Flask приложението и регистрира Blueprint-ите
├── README.md                 # този файл
├── requirements.txt          # само flask
├── test_models.py            # тестове на моделите (unittest) + демонстрация с print()
├── models/                   # МОДЕЛ – данни и бизнес логика, БЕЗ Flask
│   ├── __init__.py           # създава единствения обект workshop
│   ├── gift.py               # Gift (абстрактен) + Toy, Book, Sweet, Coal
│   ├── child.py              # Child
│   ├── workshop.py           # Workshop – логиката на работилницата
│   └── storage.py            # JsonStorage – запис/четене от JSON
├── controllers/              # КОНТРОЛЕР – Flask маршрути (Blueprint-и)
│   ├── __init__.py           # parse_int / parse_float – четене на числа от формите
│   ├── main_controller.py    # /  и  /report
│   ├── gift_controller.py    # /gifts ...
│   └── child_controller.py   # /children ...
├── templates/                # ИЗГЛЕД – Jinja2 шаблони
│   ├── base.html             # общ шаблон: меню, заглавие, flash съобщения
│   ├── _macros.html          # малки повтарящи се парчета: icon(), status()
│   ├── index.html            # начална страница с обратно броене
│   ├── report.html           # отчет
│   ├── 404.html              # страница „няма такава страница“
│   ├── gifts/    list.html, new.html
│   └── children/ list.html, new.html, detail.html, letter.html
├── static/
│   ├── style.css             # коледен дизайн (крем, борово зелено, бордо, злато)
│   ├── icons.svg             # всички иконки (SVG), без външни библиотеки
│   └── fonts/                # шрифтовете Inter и Lora с кирилица (лиценз OFL.txt)
└── data/
    └── workshop.json         # 6 деца и 10 подаръка за демонстрация
```

---

## 🌐 Маршрути

| Метод     | Адрес                        | Какво прави                                     |
|-----------|------------------------------|-------------------------------------------------|
| GET       | `/`                          | Поздрав, „До Коледа остават N дни“ и обобщение (`workshop.summary()`) |
| GET       | `/gifts`                     | Каталог, филтър `?category=Книга`, `?sort=price` |
| GET, POST | `/gifts/new`                 | Форма за нов подарък (играчка/книга/сладкиш)    |
| GET       | `/children`                  | Списък с децата и статуса им                    |
| GET, POST | `/children/new`              | Форма за ново дете                              |
| GET       | `/children/<id>`             | Детайли, точки, желания, бутони за дела         |
| POST      | `/children/<id>/deed`        | `type=good` (+1) или `type=bad` (−1)            |
| GET, POST | `/children/<id>/letter`      | Писмо – избор на до 3 подаръка                  |
| GET       | `/report`                    | Отчет на работилницата                          |

---

## 🧱 MVC – кой какво прави

| Слой           | Папка          | Правило                                                        |
|----------------|----------------|----------------------------------------------------------------|
| **Model**      | `models/`      | Данни и бизнес логика. **Няма** `import flask`, няма HTML.      |
| **View**       | `templates/`   | Само показва данни: `for`, `if`, flash. **Няма** изчисления.    |
| **Controller** | `controllers/` | Чете формата → вика метод на модела → хваща `ValueError` → `flash` → `render_template` / `redirect`. **Няма** бизнес логика. |

Пример: контролерът **не проверява** дали възрастта е между 1 и 14. Той само
извиква `workshop.add_child(...)`. Ако `Child` хвърли `ValueError`, контролерът
показва съобщението с `flash(str(error), "error")`.

---

## 🧩 Къде са четирите принципа на ООП

### 1. Абстракция
| Къде | Какво |
|------|-------|
| `models/gift.py` → `class Gift(ABC)` | Абстрактен клас с `@abstractmethod` `category()` и `production_time()`. `Gift(1, "Нещо", 5)` хвърля **TypeError**. |
| `models/workshop.py` → `class Workshop` | Скрива сложността: контролерите викат само `add_child()`, `add_gift()`, `find_child()`, `write_letter()`, `record_deed()`, `gifts_for()`, `report()`, без да знаят как работят. |
| `models/storage.py` → `class JsonStorage` | Скрива *как* се пазят данните (`load()` / `save()`). |

### 2. Капсулация
| Къде | Частен атрибут | Как се стига до него |
|------|----------------|----------------------|
| `Child` | `_age` | `@property age` + `@age.setter` – проверка 1..14 → `ValueError` |
| `Child` | `__behavior` | само за четене (`behavior`); промяна **само** с `add_good_deed()` / `add_bad_deed()` |
| `Child` | `__wishes` | `add_wish(gift)` – макс. 3 и проверка на `min_age` → `ValueError`; `wishes` връща **копие** |
| `Gift` | `__price` | `@property price` + `@price.setter` – не може да е отрицателна → `ValueError` |
| `JsonStorage` | `__path` | вижда се само вътре в класа |
| `Workshop` | `__storage` | контролерите не знаят, че има файл |

> **Защо `__` (две долни черти)?** Python прави *name mangling*:
> `child.__behavior` отвън дава `AttributeError`, а `child.behavior = 5` също дава
> грешка, защото property-то няма setter. За `_age` ползваме една черта, както в
> примера от заданието – тя е „договорка“ между програмистите, че атрибутът е вътрешен,
> а истинската защита е setter-ът с проверката.

### 3. Наследяване
| Къде | Какво |
|------|-------|
| `models/gift.py` | `Toy(Gift)`, `Book(Gift)`, `Sweet(Gift)`, `Coal(Gift)` |
| `__init__` | всеки извиква `super().__init__(gift_id, name, price)` – общият код е само в `Gift` |
| `to_dict()` | `data = super().to_dict()` + собственото поле (`min_age`, `pages`, `weight_g`) |
| `describe()` | `super().describe()` + детайл (напр. „, 320 стр.“) |
| шаблони | всички шаблони наследяват `base.html` с `{% extends "base.html" %}` |

```
          Gift (ABC)
   ┌───────┬───┴───┬────────┐
  Toy    Book   Sweet    Coal
```

### 4. Полиморфизъм
| Къде | Какво |
|------|-------|
| `Workshop.report()` | обхожда смесен списък и вика `gift.category()` и `gift.production_time()` – **без** `if type(gift) == ...` |
| `Gift.to_dict()` | записва `"category": self.category()` – всеки клас връща своя вид |
| шаблони `report.html`, `detail.html`, `letter.html`, `gifts/list.html` | викат `gift.describe()` за всеки подарък, дори за въглена |
| `__str__` | `print(gift)` дава различен текст за различните подаръци |
| `__lt__` | `sorted(gifts)` подрежда по цена (бонус „Сортиране“, бутон „Сортирай по цена“) |
| `min_age` | `Gift.min_age = 0`, а `Toy` я сменя – `Child.add_wish()` проверява `gift.min_age` за всеки вид, без `hasattr` и без `isinstance` |

---

## 💾 Съхранение (JSON)

- След **всяка** промяна `Workshop` вика `self.save()` → `JsonStorage.save()`.
- При старт `Workshop.__init__` вика `storage.load()`.
- Всеки подарък се записва с `to_dict()`, а при зареждане речникът `GIFT_TYPES`
  избира правилния клас по полето `"category"` и вика `from_dict()`.
- Желанията на детето се пазят само като **id-та** (`"wishes": [1, 5, 8]`) и при
  зареждане се свързват отново с обектите от каталога (`Child.from_dict`).
- Липсващ, празен или повреден файл → два празни списъка, приложението не гърми.

---

## 🎤 Подготовка за защитата (въпросите от заданието)

**1. Защо `Gift` е абстрактен клас? Какво става, ако опитаме да създадем обект от него?**
Защото „общ подарък“ не съществува – има само играчки, книги, сладкиши. `Gift`
описва какво *трябва* да може всеки подарък (`category()`, `production_time()`).
`Gift(1, "Нещо", 5)` хвърля `TypeError: Can't instantiate abstract class Gift...`.
Ако наследник забрави да напише някой от абстрактните методи – и той не може да се създаде.

**2. Покажете частен атрибут. Какво печелим от това, че не може да се промени директно?**
`Child.__behavior`. Отвън не може `child.behavior = 100` (няма setter) → точките се
менят само с `add_good_deed()` / `add_bad_deed()`, винаги с ±1. Печелим, че
обектът *сам* пази данните си коректни – никой не може да „излъже“ Дядо Коледа.
Същото за `__wishes`: `child.wishes.append(...)` променя само копие.

**3. Къде използвате `super()` и защо?**
В `__init__` на `Toy`, `Book`, `Sweet`, `Coal` – за да не повтаряме кода за `id`,
`name` и проверката на цената. В `to_dict()` и `describe()` – взимаме общия резултат
от `Gift` и само добавяме своето поле.

**4. Покажете място с полиморфизъм. Какво трябва да промените, ако добавите нов вид подарък?**
`Workshop.report()` – `gift.category()` и `gift.production_time()` за всякакви подаръци.
За нов вид (напр. `Puzzle`): пишем класа в `gift.py` (с `category()`,
`production_time()`, `to_dict()`, `from_dict()`) и го добавяме в речника
`GIFT_TYPES`. **`report()` не се променя изобщо.** `Workshop.CATEGORIES` се взима от
`GIFT_TYPES`, така че филтърът и отчетът го виждат сами. За да се добавя от
браузъра, трябва само ново поле във формата (`gifts/new.html`) и ред в `EXTRA_FIELDS`
в `gift_controller.py`.

**5. Ако сменим JSON файла с база данни, кои файлове ще променим?**
Само `models/storage.py` (нов клас, напр. `SqliteStorage` със същите `load()` и
`save()`) и един ред в `models/__init__.py`, където се създава хранилището.
Контролерите, шаблоните и `Workshop` не се пипат.

**6. Защо проверката за възрастта е в модела, а не в контролера?**
Защото правилото е част от данните на детето – важи навсякъде: при форма, при
зареждане от JSON, в тестовете. Ако е в контролера, може да се заобиколи (напр.
от `test_models.py` или друг маршрут). Така контролерът остава прост – само хваща
`ValueError` и показва съобщението.

**7. Проследете какво става от натискането на „Добро дело“ до обновяването на страницата.**
1. Браузърът изпраща `POST /children/3/deed` с `type=good` (бутонът във формата в `detail.html`).
2. Flask намира маршрута `deed()` в `child_controller.py`.
3. Контролерът намира детето с `workshop.find_child(3)` (или 404).
4. Вика `workshop.record_deed(child, "good")` → `child.add_good_deed()` → `__behavior += 1`.
5. `Workshop` вика `save()` → `JsonStorage` записва `data/workshop.json`.
6. Контролерът добавя `flash("Браво...", "success")` и връща `redirect` към `/children/3`.
7. Браузърът прави `GET /children/3` → `detail()` → `render_template("children/detail.html")`
   → новите точки и зеленото съобщение се показват.

---

## ✅ Чеклист от заданието

- [x] 1 абстрактен клас с 2 абстрактни метода (`Gift`)
- [x] 4 наследника със собствена реализация (`Toy`, `Book`, `Sweet`, `Coal`)
- [x] `super()` в конструктора и в `to_dict()` / `describe()`
- [x] поне 3 частни атрибута (`__price`, `__behavior`, `__wishes`, `__path`, `__storage`, `_age`)
- [x] поне 2 setter-а с `ValueError` (`age`, `price`)
- [x] поне 2 места с полиморфизъм (`report()`, `to_dict()`, шаблоните с `describe()`)
- [x] предефинирани `__str__` и `__lt__`
- [x] **бонус:** сортиране по цена с `__lt__` и автоматични тестове с `unittest`

## 🗂 Какво да НЕ се слага в .zip архива
Папките `__pycache__` и `venv`.
