from abc import ABC, abstractmethod
import copy
import random

from colorama import Fore

from event_log import GameEvent
from typing import TYPE_CHECKING

import balance

if TYPE_CHECKING:
    from manager import EventManager

"""
Порядок выполнения ивентов:
1. __init__ на этапе первоначальной загрузки
2. fire когда ивент выполняется ночью
2.1 callback для интерактивных ивентов
3. __str__ Когда в конце ночи ивент рендерится в журнал
"""
class DailyEvent(GameEvent, ABC):
    '''Ежедневное событие'''
    def __init__(self) -> None:
        super().__init__("")

    @abstractmethod
    def __str__(self) -> str:
        '''Что будет показано в логах утром'''
        pass

    @abstractmethod
    def fire(self, manager: 'EventManager'):
        '''Выполнение события'''
        manager.log_event(self)

        # Убираем себя, всех родителей и потомков из списка событий на сегодня
        # Мало ли 2 засухи вылетит или ещё чего похуже
        # По идее это вовзвращает первого родителя в случае множественного наследования
        parent = self.__class__
        while parent != DailyEvent: # Мы не хотим удалить вообще всё
            assert parent is not None # pylance злится
            manager.exclude_events(parent)
            parent = parent.__base__
        children = self.__class__.__subclasses__()
        while len(children) > 0:
            child = children[0]
            manager.exclude_events(child)
            children += child.__subclasses__()
            children.pop(0)


class Drought(DailyEvent):
    def fire(self, manager: 'EventManager'):
        super().fire(manager)
        farm = manager.farm
        for plot in farm.plots:
            plot.water_level -= 1
        manager.exclude_events(Rain)

    def __str__(self) -> str:
        return "Выдался сухой день"

class Rain(DailyEvent):
    def fire(self, manager):
        super().fire(manager)
        farm = manager.farm
        for plot in farm.plots:
            plot.water_level += 1
        manager.exclude_events(Drought)

    def __str__(self) -> str:
        return "Дождь!"
    

class InteractiveEvent(DailyEvent, ABC):
    @abstractmethod
    def callback(self, choice_index: int):
        '''Ввод пользователя в ответ на событие'''
        pass


class DisesaseOutbreak(InteractiveEvent):
    '''Пример интерактивного ивента'''
    def fire(self, manager):
        super().fire(manager)
        self.game = manager.game
        self.cured = False
        self.proc = False

        farm = manager.farm
        animals_infected = random.randint(0, 2)
        animals = copy.copy(farm.animals)
        random.shuffle(animals)
        animals = animals[:min(len(animals), animals_infected + 1)]
        self.infected = animals

        self.cure_price = random.randint(balance.BASE_DISEASE_HEAL_PRICE // 2, int(balance.BASE_DISEASE_HEAL_PRICE * 1.5)) * len(animals)
        self.cure_available = self.game.farmer.coins >= self.cure_price

        # Ну и функциональная духотища
        self.game.choice_event(f"Болезнь!\n\nЖивотные {', '.join(list(map(lambda i: i.data.name, animals)))} заразились {Fore.RED}ужасной{Fore.RESET} болезнью!\n",
                               [f"{'' if self.cure_available else Fore.RED + '(НЕДОСТУПНО)'}Вылечить — {self.cure_price}{'' if self.cure_available else '  НЕДОСТАТОЧНО СРЕДСТВ'}",
                                f"{Fore.RED}Ничего не делать и понадеяться на лучшее"],
                               self.callback)

    def callback(self, choice_index: int):
        if choice_index == 0 and self.cure_available and self.game.farmer.spend(self.cure_price):
            self.cured = True
        if not self.cured:
            for animal in self.infected:
                if random.random() > 0.3:
                    animal.die()
                    self.proc = True

    def __str__(self) -> str:
        if self.proc:
            return Fore.RED + "Некоторые животные передохли от болезни!"
        return Fore.GREEN + "Жертв болезни не обнаружилось"

