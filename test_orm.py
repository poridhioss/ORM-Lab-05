# test_orm.py

import sqlite3
import pytest


def test_create_db(db):
    assert isinstance(db.conn, sqlite3.Connection)
    assert db.tables == []


def test_define_tables(Author, Book):
    assert Author.name.type == str
    assert Book.author.table == Author

    assert Author.name.sql_type == "TEXT"
    assert Author.age.sql_type == "INTEGER"


def test_create_tables(db, Author, Book):
    db.create(Author)
    db.create(Book)

    assert Author._get_create_sql() == "CREATE TABLE IF NOT EXISTS author (id INTEGER PRIMARY KEY AUTOINCREMENT, age INTEGER, name TEXT);"
    assert Book._get_create_sql() == "CREATE TABLE IF NOT EXISTS book (id INTEGER PRIMARY KEY AUTOINCREMENT, author_id INTEGER, published INTEGER, title TEXT);"

    for table in ("author", "book"):
        assert table in db.tables


def test_create_author_instance(db, Author):
    db.create(Author)

    nabil = Author(name="Ahnaf Nabil", age=24)

    assert nabil.name == "Ahnaf Nabil"
    assert nabil.age == 24
    assert nabil.id is None


def test_save_author_instances(db, Author):
    db.create(Author)

    nabil = Author(name="Ahnaf Nabil", age=24)
    db.save(nabil)
    assert nabil._get_insert_sql() == (
        "INSERT INTO author (age, name) VALUES (?, ?);",
        [24, "Ahnaf Nabil"]
    )
    assert nabil.id == 1

    minhaz = Author(name="Minhaz Jisun", age=24)
    db.save(minhaz)
    assert minhaz.id == 2

    fazlul = Author(name="Fazlul Karim", age=24)
    db.save(fazlul)
    assert fazlul.id == 3

    yasin = Author(name="Yasin Arafat", age=24)
    db.save(yasin)
    assert yasin.id == 4


def test_query_all_authors(db, Author):
    db.create(Author)
    nabil = Author(name="Ahnaf Nabil", age=24)
    minhaz = Author(name="Minhaz Jisun", age=24)
    db.save(nabil)
    db.save(minhaz)

    authors = db.all(Author)

    assert Author._get_select_all_sql() == (
        "SELECT id, age, name FROM author;",
        ["id", "age", "name"]
    )
    assert len(authors) == 2
    assert type(authors[0]) == Author
    assert {a.age for a in authors} == {24, 24}
    assert {a.name for a in authors} == {"Ahnaf Nabil", "Minhaz Jisun"}


def test_get_author(db, Author):
    db.create(Author)
    nabil = Author(name="Ahnaf Nabil", age=24)
    db.save(nabil)

    nabil_from_db = db.get(Author, id=1)

    assert Author._get_select_where_sql(id=1) == (
        "SELECT id, age, name FROM author WHERE id = ?;",
        ["id", "age", "name"],
        [1]
    )
    assert type(nabil_from_db) == Author    
    assert nabil_from_db.age == 24
    assert nabil_from_db.name == "Ahnaf Nabil"
    assert nabil_from_db.id == 1


def test_get_book(db, Author, Book):
    db.create(Author)
    db.create(Book)
    nabil = Author(name="Ahnaf Nabil", age=24)
    minhaz = Author(name="Minhaz Jisun", age=24)
    book = Book(title="The Art of Learning", published=False, author=nabil)
    book2 = Book(title="Great Expectations", published=True, author=minhaz)
    db.save(nabil)
    db.save(minhaz)
    db.save(book)
    db.save(book2)

    book_from_db = db.get(Book, 2)

    assert book_from_db.title == "Great Expectations"
    assert book_from_db.author.name == "Minhaz Jisun"
    assert book_from_db.author.id == 2


def test_query_all_books(db, Author, Book):
    db.create(Author)
    db.create(Book)
    nabil = Author(name="Ahnaf Nabil", age=24)
    minhaz = Author(name="Minhaz Jisun", age=24)
    book = Book(title="The Art of Learning", published=False, author=nabil)
    book2 = Book(title="Great Expectations", published=True, author=minhaz)
    db.save(nabil)
    db.save(minhaz)
    db.save(book)
    db.save(book2)

    books = db.all(Book)

    assert len(books) == 2
    assert books[1].author.name == "Minhaz Jisun"


def test_update_author(db, Author):
    db.create(Author)
    nabil = Author(name="Ahnaf Nabil", age=24)
    db.save(nabil)

    nabil.age = 25
    nabil.name = "Nabil Ahmed"
    db.update(nabil)

    nabil_from_db = db.get(Author, id=nabil.id)

    assert nabil_from_db.age == 25
    assert nabil_from_db.name == "Nabil Ahmed"


def test_delete_author(db, Author):
    db.create(Author)
    nabil = Author(name="Ahnaf Nabil", age=24)
    db.save(nabil)

    db.delete(Author, id=1)

    with pytest.raises(Exception):
        db.get(Author, 1)