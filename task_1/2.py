class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        if amount > 0:
            self.balance += amount
        else: # Доп. Задание
            print("Нельзя положить отрицательную сумму")

    def withdraw(self, amount):
        if amount <= 0: # Доп. задание
            print("Нельзя снять отрицательную сумму")
            return
        if amount > self.balance:
            print("Недостаточно средств")
            return
        self.balance -= amount

    def show_balance(self):
        print(f"Текущий баланс: {self.balance}")


account = BankAccount("Анна", 1000)
account.deposit(500)
account.withdraw(300)
account.show_balance()
account.withdraw(-1200)
