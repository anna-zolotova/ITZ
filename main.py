"""
Главный модуль игры "Хроники Забвенного Леса".
Запускает основной игровой цикл и меню.
"""

import os # для работы с системой (очистка консоли)
import sys # для выхода из программы
from game_core import GameCore
from player import Player
from artifact_vault import ArtifactVault

# очищает консоль для лучшей читаемости
def clear_console() -> None:
    os.system('cls' if os.name == 'nt' else 'clear')

# показывает главное меню игры
def show_main_menu() -> None:
    print("=" * 40)
    print("        ХРОНИКИ ЗАБВЕННОГО ЛЕСА")
    print("=" * 40)
    print("1. Новая игра")
    print("2. Загрузить игру")
    print("3. Выйти")
    print("=" * 40)

# создает нового персонажа с выбором класса
def create_new_character() -> Player:
    clear_console()
    print("╔══════════════════════════════════════╗")
    print(" ║         СОЗДАНИЕ ПЕРСОНАЖА           ║")
    print(" ╚══════════════════════════════════════╝")

    while True:
        print("\nВыберите класс героя:")
        print("1. Воин - мастер меча и щита (Высокая защита, средний урон)")
        print("2. Маг - повелитель стихий (Высокий урон, низкая защита)")
        print("3. Лучник - смерть издалека (Средний урон, высокая ловкость)")

        try:
            choice = int(input("\nВаш выбор (1-3): "))

            if choice == 1:
                return Player("Воин", health=150, attack_power=25, defense=15)
            elif choice == 2:
                return Player("Маг", health=100, attack_power=45, defense=5)
            elif choice == 3:
                return Player("Лучник", health=120, attack_power=35, defense=10)
            else:
                print("Пожалуйста, выберите число от 1 до 3!")
        except ValueError:
            print("Введите корректное число!")

# главная функция, запускающая игру
def main() -> None:
    game = None

    while True:
        clear_console()
        show_main_menu()

        try:
            choice = int(input("\nВаш выбор: "))

            if choice == 1:
                # новая игра
                player = create_new_character()
                vault = ArtifactVault()
                game = GameCore(player, vault)

                # автоматическая генерация артефактов если копилка пуста
                if vault.get_total_artifacts() == 0:
                    print("\nКопилка артефактов пуста! Генерирую новые...")
                    vault.generate_new_artifacts()

                game.start_game()

            elif choice == 2:
                # загрузка игры
                try:
                    game = GameCore.load_game()
                    if game:
                        print(f"\nИгра загружена! Добро пожаловать, {game.player.name}!")
                        input("Нажмите Enter чтобы продолжить...")
                        game.start_game()
                except FileNotFoundError:
                    print("\nСохранение не найдено! Начните новую игру.")
                    input("Нажмите Enter чтобы продолжить...")

            elif choice == 3:
                # выход
                print("\nСпасибо за игру! До встречи в Забвенном Лесу!")
                sys.exit() # завершает программу

            else:
                print("\nНеверный выбор! Попробуйте снова.")
                input("Нажмите Enter чтобы продолжить...")

        except ValueError:
            print("\nПожалуйста, введите число!")
            input("Нажмите Enter чтобы продолжить...")
        except KeyboardInterrupt:
            print("\n\nИгра прервана. До свидания!")
            sys.exit()


if __name__ == "__main__":
    main()