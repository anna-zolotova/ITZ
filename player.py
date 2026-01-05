"""
Модуль с классами персонажей игры.
Реализует базового персонажа и противников.
"""

from dataclasses import dataclass, field # dataclass позволяет легко создавать классы с полями
from typing import List, Dict, Any, Tuple # для подсказок типов: списки, словари и кортежи
import random

# базовый класс для всех персонажей игры
@dataclass
class Character:
    name: str
    health: int
    attack_power: int
    defense: int
    artifacts: List[str] = field(default_factory=list)

# проверяет, жив ли персонаж
    def is_alive(self) -> bool:
        return self.health > 0

# наносит урон персонажу с учетом защиты
    def take_damage(self, damage: int) -> int:
        actual_damage = max(1, damage - self.defense)
        self.health -= actual_damage
        print(f"{self.name} получает {actual_damage} урона! Осталось HP: {max(0, self.health)}")
        return actual_damage

# добавляет артефакт персонажу
    def add_artifact(self, artifact: str) -> None:
        self.artifacts.append(artifact)
        print(f" {self.name} получает артефакт: {artifact}!")

# конвертирует персонажа в словарь для сохранения
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'health': self.health,
            'attack_power': self.attack_power,
            'defense': self.defense,
            'artifacts': self.artifacts.copy() # копия списка артефактов
        }
# создает персонажа из словаря
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Character':
        return cls(
            name=data['name'],
            health=data['health'],
            attack_power=data['attack_power'],
            defense=data['defense'],
            artifacts=data['artifacts'].copy() # копия артефактов
        )

# класс игрока с дополнительными возможностями
class Player(Character):

# инициализирует игрока
    def __init__(self, name: str, health: int, attack_power: int, defense: int):
        super().__init__(name, health, attack_power, defense) # вызываем конструктор базового класса
        self.choices: List[str] = [] # список всех выборов игрока
        self.story_progress: int = 0 # прогресс по главам
        self.current_location: str = "Начало пути"
        self.potions: int = 3 # количество зелий здоровья

# запоминает выбор игрока
    def make_choice(self, choice: str) -> None:
        self.choices.append(choice)

# показывает статистику игрока
    def show_stats(self) -> None:
        print(f"\n{'=' * 40}")
        print(f"СТАТИСТИКА ИГРОКА")
        print(f"{'=' * 40}")
        print(f"Имя: {self.name}")
        print(f"Здоровье: {self.health}")
        print(f"Атака: {self.attack_power}")
        print(f"Защита: {self.defense}")
        print(f"Зелья здоровья: {self.potions}")
        print(f"Артефакты: {len(self.artifacts)}")
        if self.artifacts:
            print("Список артефактов:")
            for artifact in self.artifacts:
                print(f"  - {artifact}")
        print(f"Прогресс: {self.story_progress}/3 глав")
        print(f"{'=' * 40}")

        print(f"\n Прогресс: {self.story_progress}/3 глав")

# использует зелье здоровья
    def use_potion(self) -> bool:
        if self.potions > 0:
            # определяем максимальное здоровье в зависимости от класса
            max_health = {
                "Воин": 150,
                "Маг": 100,
                "Лучник": 120
            }.get(self.name, 100)

            # восстанавливаем 30% от максимального здоровья
            heal_amount = int(max_health * 0.3)
            self.health += heal_amount
            self.potions -= 1

            # не даем превысить максимальное здоровье
            if self.health > max_health:
                actual_heal = max_health - (self.health - heal_amount)
                self.health = max_health
                print(f"\n Вы выпили зелье здоровья! +{actual_heal} HP")
            else:
                print(f"\n Вы выпили зелье здоровья! +{heal_amount} HP")

            print(f" Осталось зелий: {self.potions}")
            print(f" Текущее здоровье: {self.health}/{max_health}")
            return True
        else:
            print("\n У вас нет зелий здоровья!")
            return False

# класс монстра
class Monster(Character):

# инициализирует монстра
    def __init__(self, name: str, health: int, attack_power: int, defense: int,
                 description: str, faction: str = "", special_ability: str = ""):
        super().__init__(name, health, attack_power, defense) # вызываем конструктор базового класса
        self.description = description # описание монстра
        self.faction = faction # какая фракция
        self.special_ability = special_ability # особая способность
        self.catchphrases = [] # реплики
        self.used_cries = []  # список использованных реплик


    def battle_cry(self) -> None:
        """Боевой клич монстра."""
        cries = [
            f"{self.name} рычит: 'Твоя судьба предрешена, смертный!'",
            f"{self.name} вопит: 'Смерть пришла за тобой, и я её орудие!'",
            f"{self.name} смеется: 'Какое счастье! Новый жертвенный агнец явился!'",
            f"{self.name} провозглашает: 'Кровь твоя оросит эти земли, кости станут моим троном!'",
            f"{self.name} говорит почти с сожалением: 'Жаль, что ты выбрал этот путь...'",
            f"{self.name} ухмыляется: 'Давай, покажи на что способен! Умри достойно!'"
        ]
        # доступные крики (те, что еще не использовались)
        available_cries = [cry for cry in cries if cry not in self.used_cries]

        if not available_cries:
            # если все крики использованы, сбрасываем список
            self.used_cries.clear()
            available_cries = cries

        # выбираем случайный крик из доступных
        selected_cry = random.choice(available_cries)
        self.used_cries.append(selected_cry)

        print(f"\n {selected_cry}")

# специальная атака монстра
    def special_attack(self, player: Player) -> Tuple[int, str]:
        # если способности нет, ничего не делаем
        if not self.special_ability:
            return 0, ""

        effects = {
            "яд": (random.randint(5, 15), "Ядовитый укус! Вы отравлены!"),
            "огонь": (random.randint(10, 20), "Огненная вспышка! Вы горите!"),
            "лед": (random.randint(8, 18), "Ледяное дыхание! Вы замедлены!"),
            "магия": (random.randint(15, 30), "Взрыв магии! Ваша защита ослаблена!"),
            "земля": (random.randint(12, 22),"Каменный град! Вы оглушены!"),
            "призрак": (random.randint(11, 21), "Призрачное касание! Проходит сквозь защиту!")

        }

        if self.special_ability in effects:
            bonus_damage, message = effects[self.special_ability]
            return bonus_damage, message
        return 0, ""

