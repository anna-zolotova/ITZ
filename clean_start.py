"""
Скрипт для очистки сохранений и перезапуска игры.
"""

import os # импортируем модуль для работы с файлами и папками
import shutil # модуль для работы с удалением папок и их содержимого


# удаляет все файлы сохранения игры
def clean_game_files():
    files_to_remove = [
        "artifacts.json",
        "game_save.dat",
        "credentials.txt"
    ]

    print(" Очистка файлов сохранения...")

    for file in files_to_remove: # проходим по каждому файлу в списке
        if os.path.exists(file): # проверяем, существует ли файл
            os.remove(file)
            print(f" Удален: {file}")
        else:
            print(f" Не найден: {file}")

    # удаляем __pycache__
    if os.path.exists("__pycache__"):
        shutil.rmtree("__pycache__")
        print(" Удалена папка __pycache__")

    print("\n Очистка завершена! Запустите main.py для начала новой игры.")

# этот блок позволяет запустить очистку, если скрипт запускается напрямую
if __name__ == "__main__":
    clean_game_files() # вызываем функцию очистки