import sqlite3
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Category, Product


class CategoryRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, category: Category) -> Category:
        self.session.add(category)
        self.session.commit()
        self.session.refresh(category)
        return category

    def get_by_id(self, category_id: int) -> Category | None:
        return self.session.get(Category, category_id)

    def get_all(self) -> list[Category]:
        return list(self.session.scalars(select(Category).order_by(Category.name)))

    def update(self, category: Category) -> Category:
        self.session.commit()
        self.session.refresh(category)
        return category

    def delete(self, category: Category) -> None:
        self.session.delete(category)
        self.session.commit()


class ProductRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, product: Product) -> Product:
        self.session.add(product)
        self.session.commit()
        self.session.refresh(product)
        return product

    def get_by_id(self, product_id: int) -> Product | None:
        return self.session.get(Product, product_id)

    def get_all(self) -> list[Product]:
        return list(self.session.scalars(select(Product).order_by(Product.name)))

    def filter_by_category(self, category_id: int) -> list[Product]:
        statement = select(Product).where(Product.category_id == category_id).order_by(Product.name)
        return list(self.session.scalars(statement))

    def update(self, product: Product) -> Product:
        self.session.commit()
        self.session.refresh(product)
        return product

    def delete(self, product: Product) -> None:
        self.session.delete(product)
        self.session.commit()

    def stock_value(self) -> Decimal:
        products = self.get_all()
        return sum((Decimal(str(item.price)) * item.quantity for item in products), Decimal("0"))

    def most_expensive(self) -> Product | None:
        statement = select(Product).order_by(Product.price.desc(), Product.id).limit(1)
        return self.session.scalar(statement)

    def dbapi_filter_by_category(self, database_path: str | Path, category_name: str) -> list[tuple]:
        """Параметризований пошук через стандартний Python DB-API (sqlite3)."""
        with sqlite3.connect(database_path) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            cursor = connection.execute(
                """
                SELECT p.id, p.name, p.price, p.quantity, p.description, c.name
                FROM products AS p
                JOIN categories AS c ON c.id = p.category_id
                WHERE c.name = ?
                ORDER BY p.name
                """,
                (category_name,),
            )
            return cursor.fetchall()
