class Student:
    def __init__(self, name: str, course: int, average_grade: float):
        self.name = str(name)
        self.course = int(course)
        self.average_grade = float(average_grade)

    def show_info(self):
        print(f"Студент: {self.name}\nКурс: {self.course}\nСредний балл: {self.average_grade}")

    @property
    def is_excellent(self): # Доп. Задание
        return self.average_grade >= 4.5

a = Student("Иван", 2, 4.5)
b = Student("Леонид", 1, 3.777)
c = Student("Сергей", 5, 5)
a.show_info()
b.show_info()
c.show_info()
print(a.is_excellent, b.is_excellent, c.is_excellent)
