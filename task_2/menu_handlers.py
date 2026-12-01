from colorama import Fore, Style
from typing import Callable, TYPE_CHECKING

import menu_actions as actions
from balance import WIN_CONDITION
from console_utilities import choice, pause, read_int
from items import ItemStack
from animal import Animal
from event_log import *

if TYPE_CHECKING:
    from menu import Game


EVENT_COLORS = {
    StageChanged: Fore.CYAN,
    Collected: Fore.GREEN,
    Slaughtered: Fore.RED,
    Died: Fore.RED,
    Fed: Fore.YELLOW,
    Watered: Fore.BLUE,
    DayPassed: Fore.YELLOW
}


class MenuState:
    '''Стейт для машины'''

    def __init__(self, handler: 'Callable[[Game], None]') -> None:
        self.handler = handler

    def handle(self, game: 'Game') -> None:
        self.handler(game)


def state_not_implemented(game: 'Game') -> None:
    print(Fore.RED + 'Этот раздел ещё не реализован') # Так-то дебаг и его быть недолжно
    pause()
    game.state = game.STATE_MAIN_MENU


def state_main_menu(game: 'Game') -> None:
    index = choice(Style.BRIGHT + Fore.CYAN + '=== Симулятор фермера ===',
                   ['Начать игру', 'Выбор сохранения'],
                   Style.BRIGHT + 'Выход')
    if index is None:
        game.running = False
        return
    game.state = (game.STATE_FARM, game.STATE_SAVE_SELECT)[index]


def state_save_select(game: 'Game') -> None:
    index = choice(Style.BRIGHT + Fore.CYAN + '=== Выбор сохранения ===',
                   [game.describe_slot(slot) for slot in (1, 2, 3)],
                   'В главное меню')
    if index is None:
        game.state = game.STATE_MAIN_MENU
        return
    slot = index + 1
    loaded = game.load(slot)
    if loaded is None:
        print(Fore.RED + 'Слот пуст или повреждён — загрузить нельзя')
        pause()
        return
    game.__dict__.update(loaded.__dict__)
    print(Fore.GREEN + f'Загружено: слот {slot}')
    game.state = game.STATE_FARM


def state_event_log(game: 'Game') -> None:
    print(Style.BRIGHT + Fore.CYAN + '=== Журнал событий ===')
    events = game.log.flush()
    game.events_shown = 0
    if not events:
        print('За последние дни событий не было')
    for event in events:
        print(EVENT_COLORS.get(type(event), '') + str(event))
    pause()
    game.state = game.STATE_FARM


def state_farm(game: 'Game') -> None:
    game.render_status()
    options = [str(action) for action in actions.FARM_ACTIONS]
    index = choice('Выберите действие:', options, 'В главное меню')
    if index is None:
        game.state = game.STATE_MAIN_MENU
        return
    action = actions.FARM_ACTIONS[index]
    done = action.run(game)
    if action is not actions.END_DAY:
        show_event_log(game)
    if done and action.costs_action:
        game.farm.actions_left -= 1
        if game.farm.actions_left <= 0:
            game.advance_day()
            if game.state != game.STATE_EVENT and not game.won:
                game.state = game.STATE_EVENT_LOG


def show_event_log(game: 'Game') -> None:
    events = game.log.since(game.events_shown)
    if not events:
        return
    for event in events:
        print(EVENT_COLORS.get(type(event), '') + str(event))
    game.events_shown += len(events)
    pause()


def complete_purchase(game: 'Game', price: int | float) -> bool:
    if not game.farmer.spend(price):
        game.log.bad_text('Недостаточно монет')
        return False
    return True


def state_shop_main(game: 'Game') -> None:
    index = choice(Style.BRIGHT + Fore.CYAN + f'=== Магазин | Монеты: {game.farmer.coins} ===',
                   ['Семена', 'Животные', 'Улучшения', 'Статистика'],
                   'Назад на ферму')
    if index is None:
        game.state = game.STATE_FARM
        return
    game.state = (game.STATE_SHOP_CROPS, game.STATE_SHOP_ANIMALS, game.STATE_SHOP_UPGRADES, game.STATE_SHOP_STATS)[index]


def state_shop_crops(game: 'Game') -> None:
    entries = game.shop.seeds + game.shop.feeds
    index = choice(Style.BRIGHT + Fore.CYAN + f'=== Магазин: семена и корма | Монеты: {game.farmer.coins} ===',
                   [entry.render() for entry in entries],
                   'Назад в магазин')
    if index is None:
        game.state = game.STATE_SHOP_MAIN
        return
    entry = entries[index]
    affordable = game.farmer.coins // item.price if (item := entry.item) else 0
    if affordable < 1:
        game.log.bad_text('Недостаточно монет')
        show_event_log(game)
        return
    quantity = read_int(f'Сколько купить (1–{affordable}): ', 1, affordable)
    if not complete_purchase(game, quantity * item.price):
        show_event_log(game)
        return
    game.farmer.inventory.add_stack(ItemStack(item, quantity))
    game.log.good_text(f'Куплено: {item.name} x {quantity}')
    show_event_log(game)


def state_shop_animals(game: 'Game') -> None:
    index = choice(Style.BRIGHT + Fore.CYAN + f'=== Магазин: животные| Монеты: {game.farmer.coins} ===',
                   [entry.render() for entry in game.shop.animals],
                   'Назад в магазин')
    if index is None:
        game.state = game.STATE_SHOP_MAIN
        return
    entry = game.shop.animals[index]
    pen = game.farm.free_pen()
    if pen is None:
        game.log.bad_text('Свободных загонов нет')
        show_event_log(game)
        return
    name = input(f'Кличка (Enter — «{entry.stats.name}»): ').strip() or entry.stats.name
    if not complete_purchase(game, entry.stats.price):
        show_event_log(game)
        return
    game.farm.place(Animal(entry.stats, pen, game.log, name=name))
    game.log.good_text(f'Куплено и размещено: {name}')
    show_event_log(game)


def state_shop_upgrades(game: 'Game') -> None:
    entries = game.shop.upgrades()
    index = choice(Style.BRIGHT + Fore.CYAN + '=== Магазин: улучшения ===',
                   [entry.render() for entry in entries],
                   'Назад в магазин')
    if index is None:
        game.state = game.STATE_SHOP_MAIN
        return
    entry = entries[index]
    if not complete_purchase(game, entry.price):
        show_event_log(game)
        return
    if entry.name == 'Участок':
        game.farm.add_plot()
    elif entry.name == 'Загон':
        game.farm.add_pen()
    else:
        game.farm.add_worker()
    game.log.good_text(f'Улучшение применено: {entry.name}')
    show_event_log(game)


def render_wealth_graph(history: list, height: int = 32, max_days: int = 32) -> None:
    '''График богатства по дням: медианы по корзинам дней, максимум max_days колонок, с метками дней'''
    values = [record['wealth'] for record in history]
    days = [record['day'] for record in history]
    if not values:
        print('  данных пока нет')
        return

    columns: list = []
    count = min(len(values), max_days)
    step = len(values) / count
    for i in range(count):
        start = round(i * step)
        end = round((i + 1) * step)
        chunk = sorted(values[start:end])
        mid = len(chunk) // 2
        median = chunk[mid] if len(chunk) % 2 else (chunk[mid - 1] + chunk[mid]) / 2
        day_from, day_to = days[start], days[end - 1]
        label = str(day_from) if day_from == day_to else f'{day_from}-{day_to}'
        columns.append((median, label))

    width = max(len(label) for _, label in columns) + 1
    top = max(max(m for m, _ in columns), 1)
    win_row = round(WIN_CONDITION / top * height) if max(m for m, _ in columns) >= WIN_CONDITION else None
    for level in range(height, 0, -1):
        row = ''.join(('█' if m / top * height >= level else ' ').center(width) for m, _ in columns)
        if win_row is not None and level == win_row and all(m / top * height < level for m, _ in columns):
            row = '─' * len(row)
        print(row)
    print(''.join(label.center(width) for _, label in columns))


def state_victory(game: 'Game') -> None:
    print(Style.BRIGHT + Fore.GREEN + '=== ПОБЕДА! ===')
    print(Style.BRIGHT + f'Ферма достигла богатства {WIN_CONDITION} монет на день {game.farm.day}')
    print(Style.BRIGHT + Fore.YELLOW + 'Богатство по дням:')
    for record in game.day_history:
        print(f"  День {record['day']}: {record['wealth']} монет")
    render_wealth_graph(game.day_history)
    pause()
    game.state = game.STATE_FARM


def state_event(game: 'Game') -> None:
    # pylance опять злиться, хотя если back=None, то None и не будет в результате
    index: int = choice(game.event_title, game.event_options, back=None) # type: ignore
    if game.event_callback is not None:
        game.event_callback(index)


def state_shop_stats(game: 'Game') -> None:
    game.render_status()
    pause()
    game.state = game.STATE_SHOP_MAIN


MAIN_MENU = MenuState(state_main_menu)
SAVE_SELECT = MenuState(state_save_select)
FARM = MenuState(state_farm)
EVENT_LOG = MenuState(state_event_log)
SHOP_MAIN = MenuState(state_shop_main)
SHOP_CROPS = MenuState(state_shop_crops)
SHOP_ANIMALS = MenuState(state_shop_animals)
SHOP_UPGRADES = MenuState(state_shop_upgrades)
SHOP_STATS = MenuState(state_shop_stats)
EVENT = MenuState(state_event)
VICTORY = MenuState(state_victory)
NOT_IMPLEMENTED = MenuState(state_not_implemented)
