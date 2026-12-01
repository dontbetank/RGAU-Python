import random

from items import ItemData, ItemStack


class AnimalData:
    '''
    Хранит данные о животном: имя, стадии роста, стадия смерти, максимальное время жизни (по умолчанию сумма стадий),
    цена животного, продуктивность (по умолчанию случайная в диапазоне 0.8-1.2), нижний лимит корма
    '''

    def __init__(self, name: str, stages: 'list[AnimalStage]', price, death_stage: 'AnimalStage | None' = None, max_lifetime: int | None = None, productivity: float | None = None, feed_min: int = -1, meat_item: ItemData | None = None):
        self.name = name
        self.stages = stages
        self.death_stage = death_stage or AnimalStage("Погибло", -1, None, meat_item=meat_item)
        if max_lifetime is None:
            max_lifetime = sum(s.growth_time for s in stages if s.growth_time != -1)
        self.max_lifetime = max_lifetime
        self.price = price
        self.productivity = productivity if productivity is not None else random.uniform(0.8, 1.2)
        self.feed_min = feed_min
        self.meat_item = meat_item


class AnimalStage:
    '''Хранит данные о стадии роста: название, время (-1 для финальной), производимый продукт (None, если продукта нет), интервал сбора, вес мяса и предмет мяса'''

    def __init__(self, name, growth_time, product: ItemStack | None = None, collect_interval: int = 1, meat_weight: float = 0.0, meat_item: ItemData | None = None):
        self.name = name
        self.growth_time = growth_time
        self.product = product
        self.collect_interval = collect_interval
        self.meat_weight = meat_weight
        self.meat_item = meat_item
