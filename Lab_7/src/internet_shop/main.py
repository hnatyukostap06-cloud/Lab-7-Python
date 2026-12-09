from .database import create_session, engine
from .models import Base, Category, Product
from .repositories import CategoryRepository, ProductRepository
from .services import InsufficientStockError, purchase_product


def seed_database() -> None:
    session = create_session()
    category_repo = CategoryRepository(session)
    product_repo = ProductRepository(session)
    if not category_repo.get_all():
        electronics = Category(name="Електроніка")
        accessories = Category(name="Аксесуари")
        category_repo.add(electronics)
        category_repo.add(accessories)
        product_repo.add(Product(name="Ноутбук", category=electronics, price=30000, quantity=5, description="Робочий ноутбук"))
        product_repo.add(Product(name="Мишка", category=electronics, price=800, quantity=20, description="Бездротова мишка"))
        product_repo.add(Product(name="Рюкзак", category=accessories, price=1200, quantity=12, description="Міський рюкзак"))
    session.close()


def main() -> None:
    Base.metadata.create_all(engine)
    seed_database()

    session = create_session()
    try:
        category_repo = CategoryRepository(session)
        product_repo = ProductRepository(session)
        print("Категорії:")
        for category in category_repo.get_all():
            print(f"- {category.id}: {category.name}")
        print("\nТовари:")
        for product in product_repo.get_all():
            print(f"- {product.name}: {product.price} грн, залишок {product.quantity}")
        print(f"\nВартість усіх залишків: {product_repo.stock_value()} грн")
        print(f"Найдорожчий товар: {product_repo.most_expensive().name}")

        first_product = product_repo.get_all()[0]
        purchase_product(session, first_product.id, 1)
        print("Покупка 1 одиниці виконана.")

        try:
            purchase_product(session, first_product.id, 100000)
        except InsufficientStockError as exc:
            print(f"Rollback: {exc}")

        print("\nФільтрація через DB-API:")
        from .database import DEFAULT_DATABASE
        for row in product_repo.dbapi_filter_by_category(DEFAULT_DATABASE, "Електроніка"):
            print(row)
    finally:
        session.close()


if __name__ == "__main__":
    main()
