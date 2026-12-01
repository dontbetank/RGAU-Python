class ItemData:
    '''
    Хранит данные о предмете: название, цена продажи, поддержка дробного хранения,
    бонус продуктивности от корма (None для не-корма)
    '''

    def __init__(self, name: str, price, float_storage: bool = False, feed_bonus: float | None = None):
        self.name = name
        self.price = price
        self.float_storage = float_storage
        self.feed_bonus = feed_bonus


class ItemStack:
    '''Что попадает в инвентарь. По умолчанию целое, но может быть и флоатом - то же мясо'''

    def __init__(self, item: ItemData, amount: int | float) -> None:
        if amount < 0:
            raise ValueError(f"Количество не может быть отрицательным: {amount}")
        if isinstance(amount, float) and not item.float_storage:
            raise ValueError(f"Предмет {item.name} не поддерживает дробное хранение")
        self.item = item
        self.amount = amount


EMPTY = ItemData('Пусто', 0)
EMPTY_STACK = ItemStack(EMPTY, 0)
