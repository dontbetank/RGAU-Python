from items import ItemData, ItemStack, items


class CropData:
    '''
    Хранит данные о культуре: Имя, стадии роста, стадия смерти, максимальное время жизни,
    семена, лимиты воды (погибает при выходе за них)
    '''

    def __init__(self, name: str, stages: 'list[CropStage]', seed: ItemData, death_stage: 'CropStage | None' = None, max_lifetime: int | None = None, water_min: int = -1, water_max: int = 3):
        self.name = name
        self.stages = stages
        self.death_stage = death_stage or CropStage("Сгнила", -1, ItemStack(items["Rot"], 1))
        if max_lifetime is None:
            max_lifetime = sum(s.growth_time for s in stages if s.growth_time != -1) + 1
        self.max_lifetime = max_lifetime
        self.seed = seed
        self.water_min = water_min
        self.water_max = water_max


class CropStage:
    '''Хранит данные о стадии роста: название, время (-1 для финальной), и производимый продукт'''

    def __init__(self, name, growth_time, product: ItemStack | None = None):
        self.name = name
        self.growth_time = growth_time
        self.product = product
