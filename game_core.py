"""
Основной игровой движок.
Управляет сюжетом, битвами и сохранениями.
"""

import pickle # позволяет сохранять объекты python в файл и загружать их обратно.
import random
from typing import Optional # для аннотаций типов, показывает, что переменная или функция может быть либо каким-то объектом, либо None.
from player import Player, Monster
from artifact_vault import ArtifactVault


# основной класс игры, управляющий всем процессом
class GameCore:

    SAVE_FILE = "game_save.dat" # сохраняется прогресс игры
    CREDENTIALS_FILE = "credentials.txt" # тут логин и пароль

# здесь запускаем ядро игры с игроком и копилкой артефактов
    def __init__(self, player: Player, vault: ArtifactVault):
        self.player = player
        self.vault = vault
        self.game_active = True # флаг, что игра продолжается
        self.current_chapter = 1 # текущая глава (1,2,3)

# запуск игры
    def start_game(self) -> None:
        self.authenticate_player() # сначала просим игрока войти/создать профиль

        print(f"\n{'=' * 60}")
        print(f"ДОБРО ПОЖАЛОВАТЬ В ЗАБВЕННЫЙ ЛЕС, {self.player.name}!")
        print(f"{'=' * 60}")

        while self.game_active and self.player.is_alive():
            if self.current_chapter == 1:
                self.chapter_1()
            elif self.current_chapter == 2:
                self.chapter_2()
            elif self.current_chapter == 3:
                self.chapter_3()
            else:
                self.game_active = False

        if self.player.is_alive(): # если игрок жив — показываем концовку
            self.show_ending()
        else:
            self.game_over() # если игрок умер — показываем Game Over

# аутентификация игрока через логин и пароль
    def authenticate_player(self) -> None: # сохранение-вход/создаем нового игрока
        print("\n АУТЕНТИФИКАЦИЯ")
        print("-" * 30)

        # загрузка или создание учетных данных
        try:
            with open(self.CREDENTIALS_FILE, 'r', encoding='utf-8') as f:
                saved_username = f.readline().strip()
                saved_password = f.readline().strip()
        except FileNotFoundError:
            saved_username = ""
            saved_password = ""

        if saved_username:
            # существующий пользователь
            print(f"Найден сохраненный профиль: {saved_username}")
            choice = input("Войти под этим именем? (да/нет): ").lower()

            if choice == 'да':
                self.player.name = saved_username
                return

        # создание нового или изменение имени
        while True:
            username = input("\nВведите имя героя: ").strip()
            if username:
                self.player.name = username
                password = input("Введите пароль (будет сохранен в открытом виде): ").strip()

                # Сохраняем учетные данные
                with open(self.CREDENTIALS_FILE, 'w', encoding='utf-8') as f:
                    f.write(f"{username}\n{password}")

                print(f" Профиль {username} создан!")
                break
            else:
                print("Имя не может быть пустым!")

# предлагает игроку сохраниться.
# согласился-сохраняет; нет-артефакты возвращаются в копилку
    def offer_save(self, checkpoint: str) -> None:

        print(f"\n ТОЧКА СОХРАНЕНИЯ: {checkpoint}")
        print("-" * 40)
        choice = input("Сохранить прогресс? (да/нет): ").lower()

        if choice == 'да':
            self.save_game()
            print(" Игра сохранена!")
        else:
            print(" Прогресс не сохранен! При следующей загрузке начнется с начала.")

            # Если игрок не сохраняется, возвращаем артефакты в копилку
            if self.player.artifacts:
                print("Артефакты возвращаются в копилку...")
                for artifact in self.player.artifacts[:]: # копия списка, чтобы безопасно удалять
                    self.vault.return_artifact(artifact) # возвращаем каждый артефакт обратно в копилку
                self.player.artifacts.clear() # очищаем список артефактов у игрока

# сохраняет текущее состояние игры в game_save.dat
    def save_game(self) -> None: # собираем данные для сохранения в словарь
        save_data = {
            'player': self.player.to_dict(),
            'current_chapter': self.current_chapter,
            'player_class': self.player.__class__.__name__,
            'player_choices': self.player.choices.copy()
        }

        with open(self.SAVE_FILE, 'wb') as f:
            pickle.dump(save_data, f)

# загружает сохранение игры, восстанавливает игрока и копилку артефактов
    @classmethod
    def load_game(cls) -> Optional['GameCore']:
        try:
            with open(cls.SAVE_FILE, 'rb') as f:
                save_data = pickle.load(f)

            # восстанавливаем игрока
            player_data = save_data['player']
            player = Player(
                name=player_data['name'],
                health=player_data['health'],
                attack_power=player_data['attack_power'],
                defense=player_data['defense']
            )
            player.artifacts = player_data['artifacts'].copy()
            player.choices = save_data.get('player_choices', [])

            # создаем игру
            vault = ArtifactVault() # копилка артефактов
            game = cls(player, vault) # создаем объект игры
            game.current_chapter = save_data['current_chapter'] # восстанавливаем текущую главу

            return game

        except Exception as e:
            print(f"Ошибка загрузки: {e}")
            return None

# проводит бой между игроком и монстром
    def battle(self, enemy: Monster, is_ambush: bool = False) -> bool:
        if is_ambush:
            print(f"\n{'/' * 20}")
            print(f"ВНЕЗАПНАЯ БИТВА!")
        else:
            print(f"\n{'/' * 20}")
            print(f"БИТВА: {self.player.name} vs {enemy.name}")

        print(f" {enemy.description}") # описание врага
        print(f"{'/' * 20}")

        enemy.battle_cry() # монстр говорит случайную реплику

        round_num = 1
        player_used_defense = False

        while self.player.is_alive() and enemy.is_alive():
            print(f"\n РАУНД {round_num}")
            print(f" {self.player.name}: {self.player.health} HP")
            print(f" {enemy.name}: {enemy.health} HP")
            print("-" * 40)

            # Ход игрока
            print("\n ВАШ ХОД:")
            print("1. Атаковать")
            print("2. Укрепить защиту (следующий урон -50%)")
            print("3. Попытаться убежать (40% шанс)")

            if self.player.artifacts:
                print("4. Использовать артефакт")

            if self.player.potions > 0:
                print(f"5. Выпить зелье здоровья ({self.player.potions} осталось)")

            try:
                choice = int(input("Выберите действие: "))

                if choice == 1:
                    # Атака игрока
                    damage_variation = random.randint(-5, 5)
                    total_damage = self.player.attack_power + damage_variation

                    crit_chance = random.random()
                    if crit_chance < 0.1:  # 10% шанс крита
                        total_damage *= 2
                        print(f"\n КРИТИЧЕСКИЙ УДАР! {self.player.name} атакует {enemy.name}!")
                    else:
                        print(f"\n {self.player.name} атакует {enemy.name}!")

                    enemy.take_damage(total_damage)

                elif choice == 2:
                    # укрепление защиты
                    player_used_defense = True
                    print(f"\n {self.player.name} укрепляет свою защиту!")
                    print("Следующая атака врага будет ослаблена!")

                elif choice == 3:
                    # попытка побега
                    if random.random() < 0.4:
                        print("\n Вам удалось сбежать!")
                        return True  # успешный побег-заканчиваем битву
                    else:
                        print("\n Не удалось сбежать! Вы спотыкаетесь!")
                        # после неудачной попытки битва продолжается
                        # ход переходит к врагу
                        pass  # просто продолжаем выполнение

                elif choice == 4 and self.player.artifacts:
                    # использование артефакт
                    print("\n ДОСТУПНЫЕ АРТЕФАКТЫ:")
                    for i, artifact in enumerate(self.player.artifacts, 1):
                        print(f"{i}. {artifact}")

                    try:
                        art_choice = int(input(" Выберите артефакт: ")) - 1
                        if 0 <= art_choice < len(self.player.artifacts):
                            # достаем артефакт и удаляем у игрока
                            artifact = self.player.artifacts.pop(art_choice)
                            bonus = random.randint(10, 30)
                            print(f"\n Используется {artifact}! +{bonus} к урону!")
                            enemy.take_damage(self.player.attack_power + bonus)
                    except (ValueError, IndexError):
                        print(" Неверный выбор! Пропускаем ход.")

                elif choice == 5 and self.player.potions > 0:
                    # использование зелья
                    self.player.use_potion()
                    continue

                else:
                    print(" Неверное действие! Пропускаем ход.")

            except ValueError:
                print(" Введите число! Пропускаем ход.")

            # проверяем, жив ли враг после атаки игрока
            if not enemy.is_alive():
                print(f"\n ПОБЕДА! {enemy.name} повержен!")

                # награда за победу
                artifact = self.vault.take_artifact()
                if artifact:
                    self.player.add_artifact(artifact)

                    # если копилка опустела-генерируем новые артефакты автоматически
                    if self.vault.get_total_artifacts() == 0:
                        print("\n Все артефакты собраны! Запускается магическая регенерация...")
                        self.vault.generate_new_artifacts()
                else:
                    print("Копилка артефактов пуста!")

                # восстановление здоровья
                if random.random() < 0.3:
                    heal = random.randint(5, 15)
                    self.player.health = min(self.player.health + heal,
                                             self.player.health * 2)  # Максимум удвоение изначального
                    print(f" После битвы вы чувствуете прилив сил! +{heal} HP")

                return True

            # ход врага
            print(f"\n ХОД {enemy.name}:")

            # подготовка к спецатаке (если будет)
            special_damage = 0
            special_message = ""

            # 40% шанс использовать специальную атаку (если она есть)
            if enemy.special_ability and random.random() < 0.4:
                special_damage, special_message = enemy.special_attack(self.player)
                if special_damage > 0 and special_message:
                    print(f" {special_message}")
                    print(f" Дополнительный урон: +{special_damage}")

            # базовая атака врага (всегда происходит)
            enemy_damage = enemy.attack_power + random.randint(-3, 3)

            # уменьшаем урон если игрок использовал защиту
            if player_used_defense:
                enemy_damage = max(1, enemy_damage // 2)
                print(f" Ваша защита ослабляет атаку врага!")
                player_used_defense = False  # защита действует только на один удар

            # добавляем спец урон (если был)
            enemy_damage += special_damage

            print(f" {enemy.name} атакует вас!")
            self.player.take_damage(enemy_damage)

            # проверяем, жив ли игрок после атаки врага
            if not self.player.is_alive():
                print(f"\n ПОРАЖЕНИЕ! {self.player.name} пал в бою...")
                return False

            round_num += 1

        # если вышли из цикла (маловероятно, но на всякий случай)
        return False

                # ГЛАВЫ ИГРЫ
    def chapter_1(self) -> None:
        """Первая глава: Вход в Забвенный Лес."""
        print(f"\n{'=' * 40}")
        print("ГЛАВА 1: ВХОД В ЗАБВЕННЫЙ ЛЕС")
        print(f"{'=' * 40}")

        print("""
Вы стоите на опушке древнего Забвенного Леса. 
Воздух здесь густой от запаха мха, влажной земли и чего-то... древнего. 
Деревья шепчут на языке, забытом еще до рождения твоих прадедов.
Легенды говорят, что здесь можно найти все: славу, богатство, мудрость... или смерть.
Твое сердце бьется быстрее. Приключение начинается.
""")

        print("\nПеред вами три тропы:")
        print("1. Тропа Призрачного Света - мерцающая тропинка, уходящая в чащу")
        print("2. Дорога Камней - древняя мощенная дорога, охраняемая статуями")
        print("3. Путь Реки - извилистая тропа вдоль серебристой реки, которая знает все секреты леса")

        choice = self.get_choice(3)
        self.player.make_choice(f"Глава 1: Выбор {choice}")

        # развилка сюжета
        if choice == 1:
            print("""
Вы идете по Тропе Призрачного Света. Фосфоресцирующие грибы освещают ваш путь.
Внезапно перед вами возникает Призрачный Страж - древний дух, охраняющий лес.
""")
            enemy = Monster("Призрачный Страж", 80, 20, 10,
                            "Полупрозрачная фигура в древних доспехах. Глаза горят холодным синим светом.",
                            special_ability="призрак")


        elif choice == 2:
            print("""
Вы выбираете Дорогу Камней. Каменные статуи по сторонам словно следят за вами.
Одна из статуй оживает! Каменный Голем встает на вашем пути.
""")
            enemy = Monster("Каменный Голем", 115, 15, 20,
                            "Гигантская фигура из камня и магии. Каждый шажок заставляет землю дрожать.",
                            special_ability="огонь")

        else:  # choice == 3
            print("""
Вы идете вдоль реки Лунных Вод. Вода светится мягким серебристым светом.
Из воды выпрыгивает Водяной Змей - существо из древних легенд.
""")
            enemy = Monster("Водяной Змей", 100, 25, 5,
                            "Гибкое существо с переливающейся чешуей. Глаза горят изумрудным огнем.",
                            special_ability="яд")

        # запускаем битву
        if self.battle(enemy):
            self.player.story_progress = 1 # если победили-обновляем прогресс
            self.offer_save("Конец Главы 1") # точка сохранения
            self.current_chapter = 2
        else:
            self.game_active = False # проигрыш-остановка игры

    def chapter_2(self) -> None:
        """Вторая глава: Сердце Леса."""
        print(f"\n{'=' * 40}")
        print("ГЛАВА 2: СЕРДЦЕ ЛЕСА")
        print(f"{'=' * 40}")

        print("""
Вы проникаете глубже в лес. Воздух становится гуще от магии, а деревья
будто хранят древние тайны. Вы приближаетесь к Сердцу Леса — месту,
где, по легендам, сходятся все магические потоки этого мира.
""")

        print("\nВы обнаруживаете древний круг камней. В центре - три артефакта:")
        print("1. Сияющий кристалл, пульсирующий внутренним светом")
        print("2. Древний свиток, покрытый таинственными рунами")
        print("3. Ржавый ключ, висящий в воздухе без поддержки")

        print("\nНо прежде чем вы успеваете подойти, появляются Хранители Леса.")
        print("Кем они будут?")
        print("1. Эльфийские лучники из Древнего Рода")
        print("2. Друиды, призвавшие лесных духов")
        print("3. Темные охотники, преследующие артефакты")

        choice = self.get_choice(3)
        self.player.make_choice(f"Глава 2: Выбор {choice}")

        # Разные враги в зависимости от выбора
        if choice == 1:
            print("""
Из-за деревьев появляются эльфийские лучники. Их стрелы горят магическим пламенем.
'Чужеземец, ты не должен трогать священные артефакты!' - кричит их предводитель.
""")
            enemy = Monster("Эльфийский Капитан", 95, 30, 10,
                            "Изысканные доспехи, плащ из листьев, лук, стреляющий звездами.",
                            special_ability="лед")

        elif choice == 2:
            print("""
Земля дрожит, и из деревьев появляются друиды в плащах из мха.
'Сила леса восстанет против тебя!' - гремят их голоса как один.
""")
            enemy = Monster("Верховный Друид", 110, 25, 15,
                            "Старик с посохом из живого дерева. Вокруг него кружатся листья и светлячки.",
                            special_ability="земля")

        else: # choice == 3
            print("""
Тени сгущаются, и появляются Темные Охотники в черных плащах.
'Артефакты будут нашими... а твоя душа станет нашей добычей' - шипит их лидер.
""")
            enemy = Monster("Главный Охотник", 100, 35, 8,
                            "Фигура в черных доспехах с парой магических кинжалов.",
                            special_ability="магия")

        if self.battle(enemy):
            # вторая награда
            artifact = self.vault.take_artifact()
            if artifact:
                self.player.add_artifact(artifact)

            self.player.story_progress = 2 # обновляем прогресс
            self.offer_save("Конец Главы 2") # сохранение
            self.current_chapter = 3
        else:
            self.game_active = False

    def chapter_3(self) -> None:
        """Третья глава: Трон Забвения."""
        print(f"\n{'=' * 40}")
        print("ГЛАВА 3: ТРОН ЗАБВЕНИЯ")
        print(f"{'=' * 40}")

        print("""
Вы достигаете центра леса. Здесь стоит древний Трон Забвения, вырезанный
из цельного кристалла. На троне сидит Хранитель Леса - существо, бывшее
стражем этих земель с начала времен.
""")

# ВОССТАНОВЛЕНИЕ ПЕРЕД ФИНАЛЬНОЙ БИТВОЙ
        print("\n" + "~" * 40)
        print("ПОСЛЕДНЯЯ ПЕРЕДЫШКА")
        print("~" * 40)

        print("""
Перед финальной битвой вы находите тихую поляну.
Древние духи леса, впечатленные вашей стойкостью,
делятся с вами остатками своей силы.
""")

        old_hp = self.player.health
        old_potions = self.player.potions

        self.player.health = min(self.player.health + 40, 100)
        heal_amount = self.player.health - old_hp # счет, сколько восстановилось

        self.player.potions = min(self.player.potions + 1, 3)
        potion_added = self.player.potions - old_potions # счет, добавилось ли зелье
# показываем изменения
        print(f" Здоровье: {old_hp} → {self.player.health} HP (+{heal_amount})")
        if potion_added > 0:
            print(f" Зелья: {old_potions} → {self.player.potions} (+{potion_added})")
        else:
            print(f" Зелья: {old_potions} (у вас уже максимум)")

        print("\nВы готовы к финальной битве!")
        print("~" * 50)

        print("\nХранитель медленно поднимается:")
        print("'Мало кто доходил до этого места... Твоя воля сильна, но готова ли ты")
        print("узнать истинную цену силы? Выбери свой путь:'")
        print("1. Сразиться за право владеть артефактами")
        print("2. Доказать свою мудрость в испытании разума")
        print("3. Попытаться договориться с Хранителем")

        choice = self.get_choice(3)
        self.player.make_choice(f"Глава 3: Выбор {choice}")

        # финальная битва
        enemy = Monster("Хранитель Забвенного Леса", 150, 40, 20,
                        "Существо из света и тени. Его форма постоянно меняется, отражая все страхи смотрящего.")

        if choice == 1:
            print("""
'Так быть! Силу можно взять только силой!' - говорит Хранитель.
Он поднимает руку, и вокруг вас вырастает арена из кристаллов.
""")
            # обычная битва

        elif choice == 2:
            print("""
'Мудрость? Проверим твою мудрость!' - Хранитель усмехается.
'Ответь на три вопроса древних, и ты пройдешь. Ошибись - и падешь.'
""")
            if self.riddle_challenge():
                print("\n Ты прошел испытание мудрости!")
                # Пропускаем битву и сразу награждаем
                self.player.story_progress = 3
                self.final_rewards()
                return # выходим, так как не нужен бой
            else:
                print("\n Ты не прошел испытание! Готовься к битве!")

        else:  # choice == 3
            print("""
'Договориться? Интересно...' - Хранитель склоняет голову.
'Но сначала докажи, что ты достоин разговора со мной.'
""")
            # битва с бонусом за дипломатию
            print("Твои дипломатические навыки впечатлили Хранителя!")
            print("Он атакует менее яростно.")
            enemy.attack_power = 30  # снижаем урон врага

        if self.battle(enemy):
            self.player.story_progress = 3
            self.final_rewards()
        else:
            self.game_active = False

# испытание загадками
    def riddle_challenge(self) -> bool:
        riddles = [
            {
                "question": "Я говорю без рта и слышу без ушей. У меня нет тела, но я оживаю с ветром. Что я?",
                "answers": ["эхо", "эхо"]
            },
            {
                "question": "Чем больше ты берешь, тем больше ты оставляешь позади. Что это?",
                "answers": ["шаги", "следы"]
            },
            {
                "question": "Что принадлежит тебе, но другими используется чаще, чем тобой?",
                "answers": ["имя", "твое имя"]
            }
        ]

        correct = 0 # счетчик правильных ответов
        for i, riddle in enumerate(riddles, 1):
            print(f"\nЗагадка {i}: {riddle['question']}")
            answer = input("Твой ответ: ").lower().strip()

            if answer in riddle['answers']:
                print(" Верно!")
                correct += 1
            else:
                print(f" Неверно! Правильный ответ: {riddle['answers'][0]}")

        return correct >= 2

# выдача финальных наград и завершение игры
    def final_rewards(self) -> None:
        print("\n" + "=" * 40)
        print("ПОБЕДА!")
        print("=" * 40)

        print("""
    Хранитель опускается на одно колено:
    'Ты прошел все испытания Забвенного Леса. Ты доказал свою силу, 
    мудрость и храбрость. Артефакты теперь по праву принадлежат тебе.'

    Ты подходишь к древнему кругу камней и забираешь финальные артефакты:
    """)

        # создаем конкретные финальные артефакты
        final_artifacts = [
            "Сияющий кристалл, пульсирующий внутренним светом",
            "Древний свиток, покрытый таинственными рунами",
            "Ржавый ключ, висящий в воздухе без поддержки"
        ]

        print("\n ФИНАЛЬНЫЕ НАГРАДЫ:")
        for artifact_name in final_artifacts:
            # добавляем артефакт игроку
            self.player.artifacts.append(artifact_name)
            print(f"  • {artifact_name}")

        self.player.show_stats() # итоговые характеристики
        self.offer_save("Финальное сохранение")
        self.game_active = False

# показывает концовку в зависимости от выбора
    def show_ending(self) -> None:
        print("\n" + "=" * 40)
        print("КОНЕЦ ПУТЕШЕСТВИЯ")
        print("=" * 40)

        choices = self.player.choices

        if "Глава 3: Выбор 2" in choices:
            print("""
Ты выбрал путь мудрости и прошел испытание разума. 
Хранитель провозглашает тебя Мудрейшим из Героев.
Твое имя будет вписано в Летопись Мудрецов, а твои решения
станут уроками для будущих поколений.

Ты покидаешь Забвенный Лес, неся не только артефакты,
но и мудрость веков в своем сердце.
""")
        elif "Глава 1: Выбор 1" in choices and "Глава 2: Выбор 1" in choices:
            print("""
Ты прошел через самые магические тропы леса и сражался
с благородными эльфами. Твое уважение к древним традициям
не осталось незамеченным.

Эльфийский Совет признает тебя Другом Леса. Отныне
двери эльфийских городов всегда открыты для тебя.
""")
        else:
            print("""
Твое путешествие по Забвенному Лесу подошло к концу.
Ты столкнулся с невероятными опасностями, победил могущественных
врагов и собрал редчайшие артефакты.

Легенды о твоих подвигах будут передаваться из уст в уста.
Забвенный Лес навсегда запомнит имя того, кто осмелился
бросить вызов его тайнам и вышел победителем.
""")
        # итоговые строки
        print(f"\nКонец истории, {self.player.name}!")
        print(f"Всего собрано артефактов: {len(self.player.artifacts)}")
        print("Спасибо за игру!")

# показывает экран Game Over, когда игрок погибает
    def game_over(self) -> None:
        print("\n" + "=" * 40)
        print("GAME OVER")
        print("=" * 40)
        print(f"\nГерой {self.player.name} пал в битве...")
        print("Но его история станет предупреждением для будущих искателей приключений.")
        print("\nНачать заново? (запустите игру снова)")

# просит игрока выбрать вариант, проверяет, что выбор корректный
    def get_choice(self, max_option: int) -> int:
        while True:
            try:
                choice = int(input(f"\nВаш выбор (1-{max_option}): "))
                if 1 <= choice <= max_option:
                    return choice
                else:
                    print(f"Пожалуйста, выберите число от 1 до {max_option}!")
            except ValueError:
                print("Введите корректное число!")