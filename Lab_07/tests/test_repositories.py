from decimal import Decimal
import sqlite3

import pytest

from internet_shop.models import Category, Product
from internet_shop.repositories import CategoryRepository, ProductRepository
from internet_shop.services import InsufficientStockError, purchase_product


def make_data(session):
    electronics = Category(name="Електроніка")
    accessories = Category(name="Аксесуари")
    session.add_all([
        electronics,
        accessories,
        Product(name="Ноутбук", category=electronics, price=30000, quantity=5, description="Для роботи"),
        Product(name="Мишка", category=electronics, price=800, quantity=20),
        Product(name="Рюкзак", category=accessories, price=1200, quantity=12),
    ])
    session.commit()
    return electronics, accessories


def test_category_and_product_crud(session):
    category_repo = CategoryRepository(session)
    product_repo = ProductRepository(session)

    category = category_repo.add(Category(name="Телефони"))
    product = product_repo.add(Product(name="Смартфон", category=category, price=15000, quantity=8))
    assert product_repo.get_by_id(product.id).name == "Смартфон"

    product.price = 14000
    product.quantity = 7
    product_repo.update(product)
    updated = product_repo.get_by_id(product.id)
    assert Decimal(str(updated.price)) == Decimal("14000")
    assert updated.quantity == 7

    product_repo.delete(updated)
    assert product_repo.get_by_id(product.id) is None
    category_repo.delete(category)
    assert category_repo.get_by_id(category.id) is None


def test_category_filter_stock_value_and_most_expensive(session):
    electronics, _ = make_data(session)
    repo = ProductRepository(session)

    filtered = repo.filter_by_category(electronics.id)
    assert {item.name for item in filtered} == {"Ноутбук", "Мишка"}
    assert repo.stock_value() == Decimal("180400")
    assert repo.most_expensive().name == "Ноутбук"


def test_dbapi_parameterized_category_filter(session, tmp_path):
    electronics, _ = make_data(session)
    database_path = tmp_path / "dbapi.db"

    with sqlite3.connect(database_path) as connection:
        connection.execute("CREATE TABLE categories (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL)")
        connection.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, price NUMERIC NOT NULL, quantity INTEGER NOT NULL, description TEXT, category_id INTEGER NOT NULL)")
        connection.execute("INSERT INTO categories (id, name) VALUES (?, ?)", (electronics.id, electronics.name))
        connection.execute(
            "INSERT INTO products (name, price, quantity, description, category_id) VALUES (?, ?, ?, ?, ?)",
            ("Ноутбук", 30000, 5, "Для роботи", electronics.id),
        )

    rows = ProductRepository(session).dbapi_filter_by_category(database_path, "Електроніка")
    assert len(rows) == 1
    assert rows[0][1] == "Ноутбук"


def test_successful_purchase_and_stock_update(session):
    _, _ = make_data(session)
    product = ProductRepository(session).get_all()[0]
    original_quantity = product.quantity

    updated = purchase_product(session, product.id, 2)
    assert updated.quantity == original_quantity - 2


def test_insufficient_stock_rolls_back(session):
    _, _ = make_data(session)
    product = ProductRepository(session).get_all()[0]
    original_quantity = product.quantity

    with pytest.raises(InsufficientStockError):
        purchase_product(session, product.id, original_quantity + 1)

    session.expire_all()
    unchanged = ProductRepository(session).get_by_id(product.id)
    assert unchanged.quantity == original_quantity
