class Product:
    def __init__(self, name, price, quantity):
        self.name = name
        self.price = price
        self.quantity = quantity

    def show_info(self):
        print(f"Товар: {self.name}\nЦена: {self.price}\nКоличество: {self.quantity}")

    def sell(self, count):
        if count > self.quantity:
            print("Недостаточно товара на складе")
            return
        self.quantity -= count

    def restock(self, count):
        self.quantity += count


product = Product("Клавиатура", 5000, 10)
product.sell(3)
product.restock(2)
product.show_info()
