"""
Модуль для работы с копилкой артефактов.
Управляет хранением, выдачей и генерацией артефактов.
"""

import json # чтобы сохранять артефакты в файл и читать их
import random
from typing import List, Optional # для подсказки типа переменных

# класс для управления артефактами игры
class ArtifactVault:

    ARTIFACT_FILE = "artifacts.json"
    DEFAULT_ARTIFACTS = [
        "Сердце Дракона", "Плащ Теней", "Посох Вечности",
        "Клинок Рассвета", "Щит Стражей", "Амулет Древних",
        "Сапоги Ветра", "Перстень Пламени", "Корона Льда"
    ]

# инициализирует копилку артефактов
    def __init__(self):
        self.available_artifacts: List[str] = [] # список доступных артефактов
        self.load_artifacts()

# загружает артефакты из файла или создает стандартные
    def load_artifacts(self) -> None:
        try:
            with open(self.ARTIFACT_FILE, 'r', encoding='utf-8') as f: # открываем файл для чтения
                data = json.load(f) # читаем данные из файла
                self.available_artifacts = data.get('available_artifacts', []) # берем список артефактов
        except FileNotFoundError:
            # если файл не найден, создаем начальный набор
            self.available_artifacts = self.DEFAULT_ARTIFACTS.copy() # используем стандартные артефакты
            self.save_artifacts() # сохраняем их в файл

# сохраняет артефакты в файл
    def save_artifacts(self) -> None:
        data = {
            'available_artifacts': self.available_artifacts # создаем словарь с текущими артефактами
        }
        with open(self.ARTIFACT_FILE, 'w', encoding='utf-8') as f: # открываем файл для записи
            json.dump(data, f, ensure_ascii=False, indent=2) # сохраняем данные в файл в читаемом виде

# берет случайный артефакт из копилки; возвр. имя артефакта или None если копилка пуста
    def take_artifact(self) -> Optional[str]:
        if not self.available_artifacts:
            return None

        artifact = random.choice(self.available_artifacts) # выбираем случайный артефакт
        self.available_artifacts.remove(artifact) # убираем его из списка (чтобы не повторять)
        self.save_artifacts() # сохраняем изменения в файл
        return artifact # возвращаем выбранный артефакт

# возвращает артефакт в копилку
    def return_artifact(self, artifact: str) -> None:
        if artifact not in self.available_artifacts:
            self.available_artifacts.append(artifact)
            self.save_artifacts()

# возвращает общее количество артефактов в копилке
    def get_total_artifacts(self) -> int:
        return len(self.available_artifacts)

# генерирует новый набор артефактов
    def generate_new_artifacts(self) -> None:
        print("\n Магические энергии наполняют копилку новыми артефактами!")

        new_artifacts = [
            "Око Всевидящего", "Песочные Часы Судьбы", "Ключ От Вечности",
            "Сфера Хаоса", "Книга Мертвых Языков", "Наследие Титанов",
            "Шепот Звезд", "Ядро Галактики", "Слеза Феникса",
            "Коготь Цербера", "Крылья Ангела", "Язык Дракона"
        ]

        # выбираем случайные 9 артефактов из общего списка
        self.available_artifacts = random.sample(new_artifacts, 9)
        self.save_artifacts()

        print("Копилка наполнилась новыми магическими предметами!")
        print(f"Теперь доступно {len(self.available_artifacts)} артефактов.")