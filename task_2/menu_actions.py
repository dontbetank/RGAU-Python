from colorama import Fore
from typing import Callable, TYPE_CHECKING

from balance import crops, recurring_crops
from console_utilities import choice
from crop import Crop, RecurringCrop
from animal import Animal

if TYPE_CHECKING:
    from menu import Game


SEED_MAP: dict = {}
for _, data in crops.items():
    SEED_MAP[data.seed.name] = (data, Crop)
for _, data in recurring_crops.items():
    SEED_MAP[data.seed.name] = (data, RecurringCrop)


class FarmAction:
    '''Действие игрока на ферме'''

    def __init__(self, label: str, handler, costs_action: bool = True) -> None:
        self.label = label
        self.handler = handler
        self.costs_action = costs_action

    def run(self, game: 'Game') -> bool:
        return self.handler(game)

    def __str__(self) -> str:
        mark = '' if self.costs_action else Fore.CYAN + ' (быстро)'
        return f'{self.label}{mark}'


def act_plant(game: 'Game') -> bool:
    options = []
    claimed = []
    for stack in game.farmer.inventory.stacks:
        entry = SEED_MAP.get(stack.item.name)
        if entry is None:
            continue
        options.append(f'{stack.item.name} x {stack.amount} (рост {sum(s.growth_time for s in entry[0].stages if s.growth_time != -1)} дн.)')
        claimed.append((stack, entry))
    index = choice('Выберите семена для посадки:', options)
    if index is None:
        return False
    stack, (data, cls) = claimed[index]
    if stack.amount < 1:
        game.log.bad_text('Нужно минимум одно семя')
        return False
    plot = game.farm.free_plot()
    if plot is None:
        game.log.bad_text('Свободных участков нет')
        return False
    crop = cls(data, plot, game.log)
    if not game.farm.plant(crop):
        game.log.bad_text('Не удалось посадить на этот участок')
        return False
    game.farmer.inventory.remove(stack.item, 1)
    game.log.good_text(f'Посажено: {data.name}')
    return True


def act_water(game: 'Game') -> bool:
    crops_list = game.farm.crops
    index = choice('Полив: выберите растение:',
                   [f'{crop.data.name} (вода: {crop.plot.water_level})' for crop in crops_list])
    if index is None:
        return False
    crop = crops_list[index]
    crop.water()
    return True


def act_feed(game: 'Game') -> bool:
    animals_list = [animal for animal in game.farm.animals if animal.stage_number != Animal.DEAD_STAGE]
    if not animals_list:
        game.log.bad_text('Живых животных нет')
        return False
    index = choice('Кормёжка: выберите животное:',
                   [f'{animal.name} (сытость: {animal.pen.feed_level})' for animal in animals_list])
    if index is None:
        return False
    animal = animals_list[index]
    feeds = [stack for stack in game.farmer.inventory.stacks if stack.item.feed_bonus is not None]
    if not feeds:
        game.log.bad_text('Корма закончились — купите в магазине')
        return False
    feed_index = choice('Выберите корм:',
                        [f'{stack.item.name} x {stack.amount} (бонус x{stack.item.feed_bonus})' for stack in feeds])
    if feed_index is None:
        return False
    feed_stack = feeds[feed_index]
    game.farmer.inventory.remove(feed_stack.item, 1)
    animal.feed(feed_stack.item)
    game.feed_statistics[feed_stack.item.name] = game.feed_statistics.get(feed_stack.item.name, 0) + 1
    return True


def act_collect(game: 'Game') -> bool:
    animals_list = game.farm.animals
    index = choice('Сбор: выберите животное:',
                   [f'{animal.name} ({animal.current_stage.name})' for animal in animals_list])
    if index is None:
        return False
    result = animals_list[index].produce()
    if not result.success:
        game.log.bad_text(result.reason)
        return False
    game.farmer.inventory.add_stack(result.stack)
    return True


def act_harvest(game: 'Game') -> bool:
    crops_list = game.farm.crops
    index = choice('Сбор урожая: выберите растение:',
                   [f'{crop.data.name} ({crop.current_stage.name})' for crop in crops_list])
    if index is None:
        return False
    crop = crops_list[index]
    result = crop.harvest()
    if not result.success:
        game.log.bad_text(result.reason)
        return False
    game.farmer.inventory.add_stack(result.stack)
    if crop.spent:
        game.farm.remove_crop(crop)
    return True


def act_slaughter(game: 'Game') -> bool:
    animals_list = game.farm.animals
    index = choice('Разделка: выберите животное:',
                   [f'{animal.data.name} ({animal.current_stage.name})' for animal in animals_list])
    if index is None:
        return False
    animal = animals_list[index]
    result = animal.slaughter()
    if not result.success:
        game.log.bad_text(result.reason)
        return False
    game.farmer.inventory.add_stack(result.stack)
    if animal.spent:
        game.farm.remove_animal(animal)
    return True


def act_sell(game: 'Game') -> bool:
    stacks = [stack for stack in game.farmer.inventory.stacks if stack.amount > 0]
    if not stacks:
        game.log.bad_text('Продавать нечего')
        return False
    total = 0
    while True:
        index = choice('Продажа: выберите продукцию (0 — закончить):',
                       [f'{stack.item.name} x {stack.amount} (по {stack.item.price})' for stack in stacks])
        if index is None:
            break
        stack = stacks[index]
        proceeds = stack.amount * stack.item.price
        game.farmer.inventory.remove(stack.item, stack.amount)
        game.farmer.earn(proceeds)
        total += proceeds
        game.log.good_text(f'Продано {stack.item.name} x {stack.amount} за {proceeds}')
        stacks = [stack for stack in stacks if stack.amount > 0]
        if not stacks:
            break
    if total:
        game.log.good_text(f'Итого за продажу: {total}')
    return True


def act_save(game: 'Game') -> bool:
    slots = [game.describe_slot(slot) for slot in (1, 2, 3)]
    index = choice('Сохранить игру: выберите слот:', slots, 'Отмена')
    if index is None:
        return False
    slot = index + 1
    if game.save(slot):
        game.log.good_text(f'Сохранено в слот {slot}')
    else:
        game.log.bad_text('Не удалось сохранить')
    return False


def act_shop(game: 'Game') -> bool:
    game.state = game.STATE_SHOP_MAIN
    return False

def act_end_day(game: 'Game') -> bool:
    game.advance_day()
    if game.state != game.STATE_EVENT and not game.won:
        game.state = game.STATE_EVENT_LOG
    return False


END_DAY = FarmAction('Закончить день', act_end_day, costs_action=False)


FARM_ACTIONS = [
    FarmAction('Посадить культуру', act_plant),
    FarmAction('Полить растение', act_water),
    FarmAction('Накормить животное', act_feed),
    FarmAction('Собрать продукцию с животных', act_collect),
    FarmAction('Собрать урожай', act_harvest),
    FarmAction('Разделать животное', act_slaughter),
    FarmAction('Продать продукцию', act_sell),
    FarmAction('Сохранить игру', act_save, costs_action=False),
    FarmAction('Магазин', act_shop, costs_action=False),
    END_DAY,
]
