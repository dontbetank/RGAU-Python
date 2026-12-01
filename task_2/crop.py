from abc import ABC
from balance.crops import CropData, CropStage
from event_log import EventLog
from typing import TYPE_CHECKING
from items import EMPTY_STACK, ItemStack

if TYPE_CHECKING:
    from farm import Plot


class Crop(ABC):
    DEAD_STAGE = -1
    HARVESTED_STAGE = -2
    NO_STAGE_CHANGES = -128
    HARVESTED_DEBUG_STAGE = CropStage('Собрано', -1, None)

    '''Общий класс для всех растений'''

    class ActionResult:
        '''Результат сборки урожая: успех, полученный предмет и причина провала'''

        def __init__(self, success: bool, stack: ItemStack = EMPTY_STACK, reason: str = '') -> None:
            self.success = success
            self.stack = stack
            self.reason = reason

        @classmethod
        def ok(cls, stack: ItemStack) -> 'Crop.ActionResult':
            return cls(True, stack)

        @classmethod
        def fail(cls, reason: str) -> 'Crop.ActionResult':
            return cls(False, EMPTY_STACK, reason)

    def __init__(self, data: CropData, plot: 'Plot', log: EventLog | None = None) -> None:
        self.data = data
        self.log = log
        self.plot = plot
        self.plot.crop = self
        self.stage_number = 0
        self.stage_age = 0
        self.life_time = 0
        self.spent = False

    def die(self):
        '''Самоубийство.'''
        old = self.current_stage.name
        self.advance_stage(Crop.DEAD_STAGE)
        if self.log is not None:
            self.log.died(self.data.name, old)

    def advance_stage(self, stage: int = NO_STAGE_CHANGES, reset_age: bool = True):
        if stage != self.NO_STAGE_CHANGES:
            old = self.current_stage.name
            self.stage_number = stage
            if reset_age:
                self.stage_age = 0
            if stage != self.DEAD_STAGE:
                self.log_stage_change(old)
        current = self.current_stage

        if self.stage_age >= current.growth_time and current.growth_time > 0:
            old = current.name
            self.stage_number += 1
            if self.stage_number >= self.total_stages:
                self.die()
            else:
                self.stage_age = 0
                self.log_stage_change(old)

    def log_stage_change(self, old: str):
        if self.log is None:
            return
        self.log.stage_changed(self.data.name, old, self.current_stage.name)

    def check_water(self):
        if self.plot.water_level >= self.data.water_max or self.plot.water_level <= self.data.water_min:
            self.die()
        elif self.plot.water_level > self.data.water_min:
            self.stage_age += 1

    @property
    def current_stage(self):
        '''Текущая стадия роста'''
        if self.stage_number == Crop.HARVESTED_STAGE:
            return Crop.HARVESTED_DEBUG_STAGE
        if self.stage_number == Crop.DEAD_STAGE:
            return self.data.death_stage
        return self.data.stages[self.stage_number]

    @property
    def total_stages(self):
        return len(self.data.stages)

    def advance_day(self):
        '''Смена дня для растения: смерть от воды или от времени, рост на следующую стадию'''
        if self.stage_number in (Crop.HARVESTED_STAGE, Crop.DEAD_STAGE):
            return
        self.life_time += 1
        if self.life_time > self.data.max_lifetime:
            self.die()
        self.check_water()
        self.advance_stage()

    def harvest(self):
        if self.stage_number == Crop.HARVESTED_STAGE:
            return Crop.ActionResult.fail('С этого растения урожай уже собран')
        current = self.current_stage
        stack = current.product
        if stack is None:
            return Crop.ActionResult.fail('Растение пока не даёт урожая')
        self.advance_stage(Crop.HARVESTED_STAGE)
        self.spent = True
        self.plot.crop = None
        result = ItemStack(stack.item, stack.amount)
        if self.log is not None:
            self.log.collected(self.data.name, result)
        return Crop.ActionResult.ok(result)

    def water(self):
        self.plot.water()
        if self.log is not None:
            self.log.watered(self.data.name, self.plot.water_level)


class RecurringCrop(Crop): # Сойдёт же за полиморфизм?)))
    '''Растение которое переживает сбор'''
    def harvest(self):
        current = self.current_stage
        if current is None or current.product is None:
            return Crop.ActionResult.fail('Растение пока не даёт урожая')
        stack = current.product
        self.advance_stage(self.stage_number - 1)
        result = ItemStack(stack.item, stack.amount)
        if self.log is not None:
            self.log.collected(self.data.name, result)
        return Crop.ActionResult.ok(result)
