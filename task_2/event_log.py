from collections import deque

from colorama import Fore
from items import ItemStack


class GameEvent:
    '''Базовое игровое событие'''

    def __init__(self, text: str) -> None:
        self.text = text

    def __str__(self) -> str:
        return self.text


class StageChanged(GameEvent):
    '''Смена стадии роста'''

    def __init__(self, entity: str, old: str, new: str) -> None:
        self.entity = entity
        self.old = old
        self.new = new

    def __str__(self) -> str:
        return f"{self.entity}: выросло до {self.new}"


class Collected(GameEvent):
    '''Сбор продукции'''

    def __init__(self, entity: str, stack: ItemStack) -> None:
        self.entity = entity
        self.stack = stack

    def __str__(self) -> str:
        return f"{self.entity}: собрано {self.stack.item.name} x {self.stack.amount}"


class Slaughtered(GameEvent):
    '''Разделка животного'''

    def __init__(self, entity: str, stack: ItemStack) -> None:
        self.entity = entity
        self.stack = stack

    def __str__(self) -> str:
        return f"{self.entity}: разделана ({self.stack.item.name} x {self.stack.amount})"


class Fed(GameEvent):
    '''Кормёжка животного'''

    def __init__(self, entity: str, feed_level: int, feed_name: str = '') -> None:
        self.entity = entity
        self.feed_level = feed_level
        self.feed_name = feed_name

    def __str__(self) -> str:
        return f"{self.entity}: накормлена ({self.feed_name}, сытость {self.feed_level})"


class Watered(GameEvent):
    '''Полив растения'''

    def __init__(self, entity: str, water_level: int) -> None:
        self.entity = entity
        self.water_level = water_level

    def __str__(self) -> str:
        return f"{self.entity}: полив (уровень воды {self.water_level})"


class Died(GameEvent):
    '''Гибель растения или животного'''

    def __init__(self, entity: str, former_stage: str = '') -> None:
        self.entity = entity
        self.former_stage = former_stage

    def __str__(self) -> str:
        message = f"{self.entity}: погибло"
        if self.former_stage:
            message += f" (было: {self.former_stage})"
        return message


class WealthCalculated(GameEvent):
    '''Ежедневная оценка богатства'''

    def __init__(self, day: int, wealth: int | float) -> None:
        self.day = day
        self.wealth = wealth

    def __str__(self) -> str:
        return f"Оценочное богатство на конец дня {self.day}: {self.wealth} монет"


class DayPassed(GameEvent):
    def __init__(self, new_day: int) -> None:
        self.new_day = new_day

    def __str__(self) -> str:
        return f"Наступил {self.new_day} день!"


class EventLog:
    '''Очередь игровых событий; flush возвращает накопленные события и очищает очередь'''

    def __init__(self) -> None:
        self.events = deque()

    def push(self, event: GameEvent) -> None:
        '''Закинуть любой ивент'''
        self.events.append(event)

    def stage_changed(self, entity: str, old: str, new: str) -> None:
        '''Растение/животное выросло'''
        self.push(StageChanged(entity, old, new))

    def collected(self, entity: str, stack: ItemStack) -> None:
        '''Успешный сбор чего-нибудь с растения/животного'''
        self.push(Collected(entity, stack))

    def slaughtered(self, entity: str, stack: ItemStack) -> None:
        '''Разделка животного'''
        self.push(Slaughtered(entity, stack))

    def fed(self, entity: str, feed_level: int, feed_name: str = '') -> None:
        '''Кормёжка животного'''
        self.push(Fed(entity, feed_level, feed_name))

    def watered(self, entity: str, water_level: int) -> None:
        '''Полив растения'''
        self.push(Watered(entity, water_level))

    def died(self, entity: str, former_stage: str = '') -> None:
        '''Гибель растения или животного'''
        self.push(Died(entity, former_stage))

    def wealth(self, day: int, wealth: int | float) -> None:
        '''Ежедневная оценка богатства'''
        self.push(WealthCalculated(day, wealth))

    def day_passed(self, new_day) -> None:
        '''Окончание дня'''
        self.push(DayPassed(new_day))

    def bad_text(self, txt: str) -> None:
        '''Что-то ужасное произошло'''
        self.push(GameEvent(Fore.RED + txt + Fore.RESET))

    def good_text(self, txt: str) -> None:
        '''Что-то хорошее произошло'''
        self.push(GameEvent(Fore.GREEN + txt + Fore.RESET))

    def flush(self) -> 'list[GameEvent]':
        events = list(self.events)
        self.events.clear()
        return events

    def since(self, first_index: int) -> 'list[GameEvent]':
        '''События, накопленные с индекса first_index, не очищая очередь'''
        events = list(self.events)
        return events[first_index:]
