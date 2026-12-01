from items import ItemStack, items
from .animals import AnimalData, AnimalStage
from .crops import CropData, CropStage

__all__ = ["CropData", "CropStage", "crops", "AnimalData", "AnimalStage", "animals"]

"""Нужно капитально править цифры, но плейтеста не будет"""
WIN_CONDITION = 100_000 # Суммарное общее состояние для победы
BASE_DISEASE_HEAL_PRICE = 20 # Цена лечения животных для DiseaseOutbreak

# Растения с одноразовым сбором
crops = { 
    "Wheat": CropData("Пшеница",
                         [
                            CropStage("Посеяна", 1, None),
                            CropStage("Растёт", 2, None),
                            CropStage("Созрела", 4, ItemStack(items["Wheat"], 1))
                               ],
                        items["WheatSeed"], max_lifetime=None),
    "Corn": CropData("Кукуруза",
                         [
                            CropStage("Посеяна", 1, None),
                            CropStage("Растёт", 3, None),
                            CropStage("Созрела", 4, ItemStack(items["Corn"], 1))
                               ],
                        items["CornSeed"], max_lifetime=None),
    "Potat": CropData("Картошка", # Не баг с названием, а фича
                         [
                            CropStage("Посеяна", 1, None),
                            CropStage("Растёт", 4, None),
                            CropStage("Созрела", 10, ItemStack(items["Potato"], 1))
                               ],
                        items["PotatoSeed"], max_lifetime=None),
}
# Растения, которые можно собирать несколько раз
recurring_crops = { # Ну вот зачем нам полиморфизм, всё же прилично было, функциональщина, все дела
    "Apple": CropData("Яблочное дерево",
                         [
                            CropStage("Посеяно", 1, None),
                            CropStage("Растёт", 6, None),
                            CropStage("Взрослое", 2, None),
                            CropStage("Созрело", -1, ItemStack(items["Apple"], 1))
                               ],
                        items["AppleSeed"], max_lifetime=100)
}
# Животные. Всех можно собрать много раз или разделать
animals = {
    "Chicken": AnimalData("Курица",
                         [
                            AnimalStage("Молодая", 2, None, meat_weight=0.5, meat_item=items["ChickenMeat"]),
                            AnimalStage("Взрослое", -1, ItemStack(items["Egg"], 1), 1, meat_weight=2.0, meat_item=items["ChickenMeat"])
                               ],
                         40, death_stage=AnimalStage("Погибло", -1), max_lifetime=20),
    "Sheep": AnimalData("Овца",
                         [
                            AnimalStage("Молодое", 3, None, meat_weight=3.0, meat_item=items["Mutton"]),
                            AnimalStage("Взрослое", -1, ItemStack(items["Wool"], 1), 2, meat_weight=8.0, meat_item=items["Mutton"])
                               ],
                         90, death_stage=AnimalStage("Погибло", -1), max_lifetime=70),
    "Cow": AnimalData("Корова",
                         [
                            AnimalStage("Молодое", 3, None, meat_weight=5.0, meat_item=items["Beef"]),
                            AnimalStage("Взрослое", -1, ItemStack(items["Milk"], 1), 3, meat_weight=15.0, meat_item=items["Beef"])
                               ],
                         120, death_stage=AnimalStage("Погибло", -1), max_lifetime=90)
}
