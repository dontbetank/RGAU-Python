class Book:
    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year

    def __str__(self):
        return f"{self.title} – {self.author}, {self.year}"


book = Book(
    "Мастер и Маргарита",
    "М. Булгаков",
    1967
)
print(book)
print(Book("Евгений Онегин", "А. Пушкин", 1833))
print(Book("Война и мир", "Л. Толстой", 1869))
