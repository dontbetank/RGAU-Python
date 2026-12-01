from event_log import EventLog
from items import ItemData
from typing import TYPE_CHECKING


if TYPE_CHECKING: # Циклические импорты? Нет проблем
    from crop import Crop
    from animal import Animal


class Plot:
    def __init__(self) -> None:
        self.water_level = 0
        self.crop: 'Crop | None' = None

    def water(self) -> None:
        self.water_level += 2

    def advance_day(self) -> None:
        if self.crop is not None:
            self.crop.advance_day()
            self.water_level -= 1


class Pen:
    def __init__(self) -> None:
        self.feed_level = 0
        self.feed_bonus = 1.0
        self.animal: 'Animal | None' = None

    def feed(self, feed: 'ItemData | None' = None) -> None:
        if feed is not None and feed.feed_bonus is not None:
            self.feed_level += int(3 * feed.feed_bonus)
            self.feed_bonus = feed.feed_bonus

    def advance_day(self) -> None:
        if self.animal is not None:
            self.animal.advance_day()
            self.feed_level -= 1


class Farm:
    '''Всё что нужно фермеру'''

    def __init__(self, log: EventLog | None = None, plot_count: int = 5, pen_count: int = 3, actions_per_day: int = 3) -> None:
        self.log = log
        self.day = 1
        self.actions_per_day = actions_per_day
        self.actions_left = actions_per_day
        self.plots = [Plot() for _ in range(plot_count)]
        self.pens = [Pen() for _ in range(pen_count)]
        self.crops: list[Crop] = []
        self.animals: list[Animal] = []

    def free_plot(self) -> Plot | None:
        for plot in self.plots:
            if plot.crop is None:
                return plot
        return None

    def free_pen(self) -> Pen | None:
        for pen in self.pens:
            if pen.animal is None:
                return pen
        return None

    def plant(self, crop: 'Crop') -> bool:
        if crop.plot not in self.plots or crop.plot.crop is not crop:
            return False
        self.crops.append(crop)
        return True

    def place(self, animal: 'Animal') -> bool:
        if animal.pen not in self.pens or animal.pen.animal is not animal:
            return False
        self.animals.append(animal)
        return True

    def remove_animal(self, animal: 'Animal') -> bool:
        if animal.pen not in self.pens or animal.pen.animal is not animal:
            return False
        animal.pen.animal = None
        self.animals.remove(animal)
        animal.pen.feed_level = 0
        animal.pen.feed_bonus = 1
        return True

    def remove_crop(self, crop: 'Crop') -> bool:
        if crop.plot not in self.plots or crop.plot.crop is not crop:
            return False
        crop.plot.crop = None
        self.crops.remove(crop)
        crop.plot.water_level = 0
        return True

    def add_plot(self) -> None:
        self.plots.append(Plot())

    def add_pen(self) -> None:
        self.pens.append(Pen())

    def add_worker(self) -> None:
        self.actions_per_day += 1
        self.actions_left += 1

    def advance_day(self) -> None:
        self.day += 1
        self.actions_left = self.actions_per_day
        for plot in self.plots:
            plot.advance_day()
        for pen in self.pens:
            pen.advance_day()
