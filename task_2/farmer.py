from inventory import Inventory


class Farmer:
    '''Дорогой игрок'''

    def __init__(self, name: str, coins: int = 100) -> None:
        self.name = name
        self.coins = coins
        self.inventory = Inventory()

    def earn(self, amount: int | float) -> None:
        self.coins += amount

    def spend(self, amount: int | float) -> bool:
        if self.coins < amount:
            return False
        self.coins -= amount
        return True
