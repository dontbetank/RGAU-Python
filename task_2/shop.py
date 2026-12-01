from balance.animals import AnimalData
from balance.crops import CropData
from items import ItemData, items


class ShopEntry:
    '''Запись каталога магазина'''

    def render(self) -> str: # Для рендеринга
        return self.__class__.__name__


class SeedEntry(ShopEntry):

    def __init__(self, seed: ItemData, crop: CropData) -> None:
        self.item = seed
        self.seed = seed
        self.crop = crop

    def render(self) -> str:
        return f'{self.seed.name} — {self.seed.price} монет'


class AnimalEntry(ShopEntry):

    def __init__(self, stats: AnimalData) -> None:
        self.stats = stats

    def render(self) -> str:
        return f'{self.stats.name} — {self.stats.price} монет'


class FeedEntry(ShopEntry):

    def __init__(self, feed: ItemData) -> None:
        self.item = feed
        self.feed = feed

    def render(self) -> str:
        return f'{self.feed.name} — {self.feed.price} монет (бонус продукции x{self.feed.feed_bonus})'


class UpgradeEntry(ShopEntry):

    def __init__(self, name: str, price: int) -> None:
        self.name = name
        self.price = price

    def render(self) -> str:
        return f'{self.name} — {self.price} монет'


class Shop:
    '''
    Магазин: Апгрейды, новые животные, семена растений
    У каждого раздела своя таблица для выборки
    '''

    UPGRADES = {
        'Участок': 60,
        'Загон': 90,
        'Работник (+1 действие в день)': 250,
    }

    def __init__(self, crops: 'dict[str, CropData]', recurring_crops: 'dict[str, CropData]', animals: 'dict[str, AnimalData]') -> None:
        self.seeds: 'list[SeedEntry]' = []
        for source in (crops, recurring_crops):
            for data in source.values():
                self.seeds.append(SeedEntry(data.seed, data))
        self.feeds: 'list[FeedEntry]' = [FeedEntry(item) for item in items.values() if item.feed_bonus is not None]
        self.animals: 'list[AnimalEntry]' = [AnimalEntry(stats) for stats in animals.values()]

    def upgrades(self) -> 'list[UpgradeEntry]':
        return [UpgradeEntry(name, price) for name, price in self.UPGRADES.items()]
