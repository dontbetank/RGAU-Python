import math
import os
import pickle
from typing import Callable

import colorama
from colorama import Fore, Style

from balance import WIN_CONDITION, animals, crops, recurring_crops
from items import ItemStack, items
from animal import Animal
from event_log import EventLog
from farm import Farm
from farmer import Farmer
from shop import Shop
from console_utilities import clear_console
from menu_handlers import EVENT, EVENT_LOG, FARM, MAIN_MENU, NOT_IMPLEMENTED, SAVE_SELECT, SHOP_ANIMALS, SHOP_CROPS, SHOP_MAIN, SHOP_STATS, SHOP_UPGRADES, VICTORY
from events import EventManager

class Game:
    '''
    Меню и немного утилит
    Само меню - стейт машина с аж 11 состояниями
    Все хендлеры вынесены в другой файл, парой строчек выше гигантский импорт
    '''
    STATE_MAIN_MENU = 0
    STATE_SAVE_SELECT = 1
    STATE_FARM = 2
    STATE_EVENT_LOG = 3
    STATE_SHOP_MAIN = 4
    STATE_SHOP_CROPS = 5
    STATE_SHOP_ANIMALS = 6
    STATE_SHOP_UPGRADES = 7
    STATE_SHOP_STATS = 8
    STATE_VICTORY = 9
    STATE_EVENT = 10 # Стейт который никогда не появляется в самой машине, так ли он тут нужен?

    def __init__(self, farm: Farm, farmer: Farmer, log: EventLog) -> None:
        self.farm = farm
        self.farmer = farmer
        self.log = log
        self.shop = Shop(crops, recurring_crops, animals)
        self.state = self.STATE_MAIN_MENU
        self.running = True
        self.event_manager = EventManager(self.farm, self.log, self)
        self.day_history: list = []
        self.won = False
        self.events_shown = 0
        self.feed_statistics: dict = {}
        self.event_title: str = ''
        self.event_options: list = []
        self.event_callback: 'Callable[[int], None] | None' = None
        colorama.init(autoreset=True)

    def run(self) -> None:
        handlers = {
            self.STATE_MAIN_MENU: MAIN_MENU,
            self.STATE_SAVE_SELECT: SAVE_SELECT,
            self.STATE_FARM: FARM,
            self.STATE_EVENT_LOG: EVENT_LOG,
            self.STATE_SHOP_MAIN: SHOP_MAIN,
            self.STATE_SHOP_CROPS: SHOP_CROPS,
            self.STATE_SHOP_ANIMALS: SHOP_ANIMALS,
            self.STATE_SHOP_UPGRADES: SHOP_UPGRADES,
            self.STATE_SHOP_STATS: SHOP_STATS,
            self.STATE_VICTORY: VICTORY,
        }
        while self.running:
            clear_console()
            handlers.get(self.state, NOT_IMPLEMENTED).handle(self)

    def __setstate__(self, state: dict) -> None:
        self.__dict__.update(state)
        self.day_history = state.get('day_history', [])
        self.won = state.get('won', False)
        self.feed_statistics = state.get('feed_statistics', {})
        self.events_shown = state.get('events_shown', 0)

    def estimated_wealth(self) -> int | float:
        '''Оценочное богатство: инвентарь + потенциальное мясо + продукция растений'''
        wealth = self.farmer.coins
        wealth += sum(stack.amount * stack.item.price for stack in self.farmer.inventory.stacks)
        for crop in self.farm.crops:
            product = crop.current_stage.product
            if product is not None:
                wealth += product.amount * product.item.price
        for animal in self.farm.animals:
            meat_item = animal.current_stage.meat_item
            if meat_item is None:
                continue
            wealth += animal.current_weight * animal.data.productivity * meat_item.price
        return wealth

    def choice_event(self, title: str, options: list, callback: 'Callable[[int], None] | None' = None) -> None:
        '''Событие с выбором варианта'''
        self.event_title = title
        self.event_options = list(options)
        self.event_callback = callback
        # Нестандартный подход из-за порядка вызовов, т.к. нам нужно обработать ивент прямо сейчас
        # По хорошему этот EVENT надо перенести в основной Game, но смысла нет
        EVENT.handle(self) 

    def advance_day(self) -> None:
        '''Завершение дня'''
        self.event_manager.advance_day()
        self.farm.advance_day()
        self.log.day_passed(self.farm.day)
        wealth = math.floor(self.estimated_wealth())
        self.day_history.append({'day': self.farm.day, 'wealth': wealth})
        self.log.wealth(self.farm.day, wealth)
        if not self.won and wealth >= WIN_CONDITION:
            self.won = True
            self.state = self.STATE_VICTORY

    @staticmethod
    def slot_path(slot: int) -> str:
        return f'saves/{slot}.sav'

    # Да, pickle. И что с того? Мне думать надо было?
    # Ну да, нет смысла грузить прошлые сохранения после патчей
    # Ну да, это бинарник которые руками не подправить
    # В ТЗ красивых сохранений не было
    def save(self, slot: int) -> bool:
        '''Сохранить данный объект в конкретный слот'''
        os.makedirs('saves', exist_ok=True)
        try:
            with open(self.slot_path(slot), 'wb') as file:
                pickle.dump(self, file)
            return True
        except Exception:
            return False

    @classmethod
    def load(cls, slot: int) -> 'Game | None':
        '''Загрузка объекта из слота'''
        try:
            with open(cls.slot_path(slot), 'rb') as file: 
                game = pickle.load(file) # Arbitrary Code Execution не проблема если закрыть на него глаза
        except Exception:
            return None
        return game if isinstance(game, cls) else None

    def describe_slot(self, slot: int) -> str:
        '''Краткое описание сохранения'''
        game = self.load(slot) # Благо процесс очень быстрый
        if game is None:
            state = 'повреждён' if os.path.exists(self.slot_path(slot)) else 'пусто'
            return f'Слот {slot}: {state}'
        return f'Слот {slot}: день {game.farm.day}, монет {game.farmer.coins}, богатство {game.estimated_wealth()}'

    def render_status(self) -> None:
        print(Style.BRIGHT + Fore.CYAN + f'=== День {self.farm.day} | Действия: {self.farm.actions_left}/{self.farm.actions_per_day} | Монеты: {self.farmer.coins} ===')
        print(Style.BRIGHT + Fore.YELLOW + 'Участки:')
        for crop in self.farm.crops:
            water = crop.plot.water_level
            color = Fore.RED if water >= 3 or water <= 0 else Fore.GREEN
            print(f'  {crop.data.name}: {crop.current_stage.name} (вода: {color}{water}{Fore.RESET})')
        print(Style.BRIGHT + Fore.YELLOW + 'Загоны:')
        for animal in self.farm.animals:
            if animal.stage_number == Animal.DEAD_STAGE:
                print(f'  {animal.name}: {animal.current_stage.name}')
                continue
            feed = animal.pen.feed_level
            color = Fore.RED if feed <= 0 else Fore.GREEN
            print(f'  {animal.name}: {animal.current_stage.name} (сытость: {color}{feed}{Fore.RESET})')
        print(Style.BRIGHT + Fore.YELLOW + 'Инвентарь:')
        if not self.farmer.inventory.stacks:
            print('  пусто')
        for stack in self.farmer.inventory.stacks:
            print(f'  {stack.item.name} x {stack.amount}')


def new_game() -> Game:
    log = EventLog()
    farm = Farm(log)
    farmer = Farmer('Фермер')
    farmer.inventory.add_stack(ItemStack(items['WheatSeed'], 2))
    chicken = Animal(animals['Chicken'], farm.free_pen(), log)
    farm.place(chicken)
    return Game(farm, farmer, log)


if __name__ == '__main__':
    # print(Fore.RED + "РЕЖИМ ОТЛАДКИ, НЕ РЕКОМЕНДУЕТСЯ К ЗАПУСКУ")
    new_game().run()
