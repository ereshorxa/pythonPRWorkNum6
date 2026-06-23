from sqlalchemy import create_engine, text
from sqlalchemy import MetaData, Table, Column, Integer, String, ForeignKey, insert, select, update, delete, func

engine = create_engine("postgresql+psycopg2://postgres:1234@localhost/library")

conn = engine.connect()

metadata = MetaData()

authors = Table('authors', metadata,
    Column('id', Integer(), primary_key=True),
    Column('name', String(255), nullable=False),
    Column('birth_year', Integer()),
)

books = Table('books', metadata,
    Column('id', Integer(), primary_key=True),
    Column('title', String(255), nullable=False),
    Column('year', Integer()),
    Column('author_id', Integer(), ForeignKey('authors.id'), nullable=False),
)

metadata.create_all(engine)

def deleteAllRecords():
    try:
        with engine.connect() as conn:
            # Удаляем все книги
            conn.execute(delete(books))
            # Удаляем всех авторов
            conn.execute(delete(authors))
            # Сбрасываем счетчики ID
            conn.execute(text("ALTER SEQUENCE authors_id_seq RESTART WITH 1"))
            conn.execute(text("ALTER SEQUENCE books_id_seq RESTART WITH 1"))
            conn.commit()
            print("Все записи удалены из всех таблиц, счетчики сброшены")
    except Exception as e:
        print(f'Ошибка! {e}')

def createNewAuthor(name, birth_year):
    try:
        with engine.connect() as conn:
            ins = authors.insert().values(
                name=name, birth_year=birth_year)
            conn.execute(ins)
            conn.commit()
            print(f"Автор '{name}' добавлен")
    except Exception as e:
        print(f'Ошибка! {e}')

def createNewBook(title, year, author_id):
    try:
        with engine.connect() as conn:
            ins = books.insert().values(
                title=title, year=year, author_id=author_id)
            conn.execute(ins)
            conn.commit()
            print(f"Книга '{title}' добавлена")
    except Exception as e:
        print(f'Ошибка! {e}')

def viewAuthorsName():
    with engine.connect() as conn:
        s = select(authors.c.name)
        result = conn.execute(s)
        print("\nИмена всех авторов:")
        for row in result:
            print(f"  - {row.name}")

def changeAuthorName(name, authorId):
    with engine.connect() as conn:
        try:
            upd = authors.update().where(
                authors.c.id == authorId
            ).values(
                name=name
            )
            conn.execute(upd)
            conn.commit()
            print(f"Имя автора (ID: {authorId}) изменено на '{name}'")
        except Exception as e:
            print(f'Ошибка! {e}')

def deleteBook(bookId):
    with engine.connect() as conn:
        try:
            d = books.delete().where(
                books.c.id == bookId
            )
            conn.execute(d)
            conn.commit()
            print(f"Книга (ID: {bookId}) удалена")
        except Exception as e:
            print(f'Ошибка! {e}')

def viewBooksSortedByYear():
    with engine.connect() as conn:
        s = select(books.c.title, books.c.year).order_by(books.c.year.desc())
        result = conn.execute(s)
        print("\nВсе книги (от новых к старым):")
        for row in result:
            print(f"  - {row.title} ({row.year})")

def viewBooksAfter1950():
    with engine.connect() as conn:
        s = select(books.c.title, books.c.year).where(books.c.year > 1950)
        result = conn.execute(s)
        print("\nКниги после 1950 года:")
        for row in result:
            print(f"  - {row.title} ({row.year})")

def findAuthorByName(name):
    with engine.connect() as conn:
        s = select(authors).where(authors.c.name == name)
        result = conn.execute(s)
        row = result.first()
        print(f"\nАвтор по имени '{name}':")
        if row:
            print(f"  ID: {row.id}, Имя: {row.name}, Год рождения: {row.birth_year}")
        else:
            print(f"  Автор '{name}' не найден")

def countBooks():
    with engine.connect() as conn:
        s = select(func.count()).select_from(books)
        result = conn.execute(s)
        count = result.scalar()
        print(f"\nКоличество книг: {count}")

def viewFirst3BooksAlphabetically():
    with engine.connect() as conn:
        s = select(books.c.title).order_by(books.c.title).limit(3)
        result = conn.execute(s)
        print("\nПервые 3 книги в алфавитном порядке:")
        for row in result:
            print(f"  - {row.title}")

deleteAllRecords()

print("=" * 50)
print("ДОБАВЛЯЕМ 3 АВТОРОВ")
print("=" * 50)
createNewAuthor("Лев Толстой", 1828)
createNewAuthor("Фёдор Достоевский", 1821)
createNewAuthor("Антон Чехов", 1860)

print("\n" + "=" * 50)
print("ДОБАВЛЯЕМ 5 КНИГ")
print("=" * 50)
createNewBook("Война и мир", 1869, 1)
createNewBook("Анна Каренина", 1877, 1)
createNewBook("Преступление и наказание", 1866, 2)
createNewBook("Идиот", 1869, 2)
createNewBook("Вишнёвый сад", 1904, 3)

print("\n" + "=" * 50)
print("1. ВЫВОДИМ ИМЕНА ВСЕХ АВТОРОВ")
print("=" * 50)
viewAuthorsName()

print("\n" + "=" * 50)
print("2. ИЗМЕНЯЕМ ИМЯ ОДНОГО АВТОРА")
print("=" * 50)
changeAuthorName("Л.Н. Толстой", 1)

print("\n" + "=" * 50)
print("3. УДАЛЯЕМ ОДНУ КНИГУ")
print("=" * 50)
deleteBook(5)

print("\n" + "=" * 50)
print("4. ВСЕ КНИГИ, ОТСОРТИРОВАННЫЕ ПО ГОДУ (ОТ НОВЫХ К СТАРЫМ)")
print("=" * 50)
viewBooksSortedByYear()

print("\n" + "=" * 50)
print("5. КНИГИ, ИЗДАННЫЕ ПОСЛЕ 1950 ГОДА")
print("=" * 50)
viewBooksAfter1950()

print("\n" + "=" * 50)
print("6. АВТОР ПО КОНКРЕТНОМУ ИМЕНИ")
print("=" * 50)
findAuthorByName("Фёдор Достоевский")
findAuthorByName("Антон Чехов")

print("\n" + "=" * 50)
print("7. КОЛИЧЕСТВО КНИГ ЧЕРЕЗ FUNC.COUNT()")
print("=" * 50)
countBooks()

print("\n" + "=" * 50)
print("8. ПЕРВЫЕ 3 КНИГИ В АЛФАВИТНОМ ПОРЯДКЕ")
print("=" * 50)
viewFirst3BooksAlphabetically()
