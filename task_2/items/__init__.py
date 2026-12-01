from .items import EMPTY, EMPTY_STACK, ItemData, ItemStack

__all__ = ["EMPTY", "EMPTY_STACK", "ItemData", "ItemStack", "items"]

items = {
    # Животные
    "Egg": ItemData("Яйцо", 15),
    "Milk": ItemData("Молоко", 50),
    "Wool": ItemData("Шерсть", 35),
    "ChickenMeat": ItemData("Курятина", 45, float_storage=True),
    "Mutton": ItemData("Баранина", 130, float_storage=True),
    "Beef": ItemData("Говядина", 200, float_storage=True),

    # Растения
    "Wheat": ItemData("Пшеница", 15),
    "Corn": ItemData("Кукуруза", 36),
    "Potato": ItemData("Картошка", 80),
    "Apple": ItemData("Яблоко", 120),

    # Семена
    "WheatSeed": ItemData("Семена пшеницы", 5),
    "CornSeed": ItemData("Семена кукурузы", 10),
    "PotatoSeed": ItemData("Семена картошки", 18),
    "AppleSeed": ItemData("Семена яблока", 30),

    # Корма
    "Grain": ItemData("Зерно", 3, feed_bonus=1.0),
    "Hay": ItemData("Сено", 6, feed_bonus=1.5),
    "CompoundFeed": ItemData("Комбикорм", 10, feed_bonus=2.0),

    # Продукт плохого менеджмента
    "Rot": ItemData("Гниль", 1),
}
