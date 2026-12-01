class User:
    count = 0

    def __init__(self, name):
        self.name = name
        User.count += 1

    def show_info(self): # Доп. Задание
        print(self.name)

    @classmethod
    def show_count(cls): # Доп. Задание
        print(f"Создано пользователей: {cls.count}")

user1 = User("Анна")
user2 = User("Иван")
user3 = User("Мария")
user2.show_info()
User.show_count()
