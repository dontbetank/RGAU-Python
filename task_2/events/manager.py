import random
from typing import TYPE_CHECKING
import numpy as np
from .event import *

if TYPE_CHECKING:
    from events.event import DailyEvent
    from farm import Farm
    from event_log import EventLog
    from menu import Game


class EventManager:
    '''
    Логика и инфраструктура для случайных событий
    '''
    # Варианты количества событий за день. Можно изменять на лету если нужно
    # Формат {Количество событий в день: вес}
    daily_event_amount: dict[int, int] = {
       0: 4,
       1: 3,
       2: 1
    }

    
    # Варианты возможных событий за день. Можно изменять на лету если нужно
    # Также поддерживает несколько разных инстансов одного события
    # Формат {событие: вес}
    daily_events: dict[DailyEvent, int] = {
        Drought(): 5,
        Rain(): 5,
        DisesaseOutbreak(): 1
    }


    def __init__(self, farm: 'Farm', log: 'EventLog', game: 'Game') -> None:
        self.farm = farm
        self.log = log
        self.game = game
        self.events_for_the_day = []

    def log_event(self, event: DailyEvent):
        self.log.push(event)

    def select_events(self):
        '''Выбирает количество событий на день и сами события'''
        # random быстрее написать
        event_amount = random.choices(list(self.daily_event_amount), list(self.daily_event_amount.values()), k=1)[0]

        # А вот это уже чтобы повторов не было, которые есть в Random. Встроенного нет, а велосипедить лень
        weights = np.array(list(self.daily_events.values()), dtype=float)
        weights /= weights.sum()
        events = np.array(list(self.daily_events), dtype=object)
        self.events_for_the_day = list(np.random.choice(events, size=event_amount, replace=False, p=weights))

    def fire_events(self):
        while len(self.events_for_the_day) > 0:
            self.events_for_the_day[0].fire(self)

    def exclude_events(self, *events: type):
        '''Убирает несколько типов событий из очереди на сегодня'''
        for event in events:
            self.exclude_event(event)

    def exclude_event(self, event: type):
        '''Убирает конкретный тип событий из очереди. Удаление object или DailyEvent очистит очередь. Удаление ABC по идее тоже, но лучше не проверять'''
        i = 0
        while i < len(self.events_for_the_day):
            e = self.events_for_the_day[i]
            if isinstance(e, event):
                self.events_for_the_day.pop(i)
            else:
                i += 1

    def advance_day(self):
        self.select_events()
        self.fire_events()
