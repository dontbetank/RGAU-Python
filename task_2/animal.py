from abc import ABC
from balance.animals import AnimalData
from event_log import EventLog
from typing import TYPE_CHECKING
from items import EMPTY_STACK, ItemData, ItemStack

if TYPE_CHECKING: # Для кого циклические импорты были проблемой?
    from farm import Pen 

class Animal(ABC):
    DEAD_STAGE = -1
    NO_STAGE_CHANGES = -128
    '''Общий класс для всех животных'''

    class ActionResult:
        def __init__(self, success: bool, stack: ItemStack = EMPTY_STACK, reason: str = '') -> None:
            self.success = success
            self.stack = stack
            self.reason = reason

        @classmethod
        def ok(cls, stack: ItemStack) -> 'Animal.ActionResult':
            return cls(True, stack)

        @classmethod
        def fail(cls, reason: str) -> 'Animal.ActionResult':
            return cls(False, EMPTY_STACK, reason)

    def __init__(self, data: AnimalData, pen: 'Pen', log: EventLog | None = None, name: str | None = None) -> None:
        self.data = data
        self.log = log
        self.pen = pen
        self.pen.animal = self
        self.name = name or data.name
        self.stage_number = 0
        self.stage_age = 0
        self.life_time = 0
        self.collect_age = 0
        self.current_weight = data.stages[0].meat_weight
        self.dead_weight = data.stages[0].meat_weight
        self.dead_meat_item = data.stages[0].meat_item
        self.spent = False

    def die(self):
        '''Самоубийство.'''
        old = self.current_stage.name
        self.dead_weight = self.current_weight
        self.dead_meat_item = self.current_stage.meat_item
        self.advance_stage(-1)
        if self.log is not None:
            self.log.died(self.name, old)

    def advance_stage(self, stage: int = NO_STAGE_CHANGES, reset_age: bool = True):
        if stage != self.NO_STAGE_CHANGES:
            old = self.current_stage.name
            self.stage_number = stage
            self.current_weight = self.current_stage.meat_weight
            if reset_age:
                self.stage_age = 0
            if stage != self.DEAD_STAGE:
                self.log_stage_change(old)
        current = self.current_stage
        if current is None:
            return

        if self.stage_age >= current.growth_time and current.growth_time > 0:
            old = current.name
            self.stage_number += 1
            if self.stage_number >= self.total_stages:
                self.die()
            else:
                self.current_weight = self.current_stage.meat_weight
                self.stage_age = 0
                self.log_stage_change(old)

    def log_stage_change(self, old: str):
        if self.log is None:
            return
        self.log.stage_changed(self.name, old, self.current_stage.name)

    def check_feed(self):
        if self.pen.feed_level <= self.data.feed_min:
            self.die()
        elif self.pen.feed_level > self.data.feed_min + 1:
            self.stage_age += 1
            self.collect_age += self.data.productivity

    @property
    def current_stage(self):
        '''Уборка бойлерплейта'''
        if self.stage_number == Animal.DEAD_STAGE:
            return self.data.death_stage
        return self.data.stages[self.stage_number]

    @property
    def total_stages(self):
        return len(self.data.stages)

    def advance_day(self):
        self.life_time += 1
        if self.life_time > self.data.max_lifetime:
            self.die()
        self.check_feed()
        self.advance_stage()

    def produce(self):
        stage = self.current_stage
        if stage is None or stage.product is None:
            return Animal.ActionResult.fail('Сейчас нечего собирать')
        if self.collect_age < stage.collect_interval:
            return Animal.ActionResult.fail('Продукция ещё не готова')
        self.collect_age = 0
        amount = round(stage.product.amount * self.pen.feed_bonus)
        if amount < 1:
            return Animal.ActionResult.fail('Продукция ещё не готова')
        stack = ItemStack(stage.product.item, amount)
        if self.log is not None:
            self.log.collected(self.name, stack)
        return Animal.ActionResult.ok(stack)

    def slaughter(self):
        if self.stage_number == Animal.DEAD_STAGE:
            meat_item = self.dead_meat_item
            weight = self.dead_weight
        else:
            stage = self.current_stage
            meat_item = stage.meat_item
            weight = self.current_weight
            self.dead_weight = weight
            self.dead_meat_item = meat_item
            self.die()
        if meat_item is None:
            return Animal.ActionResult.fail('Это животное не разделать')
        self.spent = True
        stack = ItemStack(meat_item, round(weight * self.data.productivity, 1))
        if self.log is not None:
            self.log.slaughtered(self.name, stack)
        return Animal.ActionResult.ok(stack)

    def feed(self, feed: ItemData | None = None) -> None:
        if self.stage_number == Animal.DEAD_STAGE:
            return
        self.pen.feed(feed)
        if self.log is not None:
            self.log.fed(self.name, self.pen.feed_level, feed.name if feed is not None else '')
