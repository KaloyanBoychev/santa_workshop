"""
Пакетът models съдържа цялата бизнес логика. Тук НЯМА Flask.

Създаваме ЕДИНСТВЕНИЯ обект workshop, който всички контролери използват:
    from models import workshop
"""

import os

from models.storage import JsonStorage
from models.workshop import Workshop

# Пътят е спрямо папката на проекта, за да работи от всяка директория.
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(PROJECT_DIR, "data", "workshop.json")

workshop = Workshop(JsonStorage(DATA_FILE))
