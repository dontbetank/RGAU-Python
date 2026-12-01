class Character:
    def __init__(self, name, health, attack_power, coins):
        self.name = name
        self.health = health
        self.attack_power = attack_power
        self.coins = coins

    def show_info(self):
        print(f"Персонаж: {self.name}\nЗдоровье: {self.health}\nАтака: {self.attack_power}\nМонеты: {self.coins}")

    def attack(self):
        return self.attack_power

    def heal(self, value):
        self.health += value

    def earn_money(self, value):
        self.coins += value

    def spend_money(self, value):
        if value <= self.coins:
            self.coins -= value


hero = Character(
    "Alex",
    100,
    15,
    50
)
hero.show_info()
print() # Чтобы видно было
hero.heal(20)
hero.earn_money(100)
hero.spend_money(30)
hero.show_info()
