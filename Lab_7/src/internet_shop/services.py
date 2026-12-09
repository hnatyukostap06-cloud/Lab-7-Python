from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .models import Product


class InsufficientStockError(Exception):
    pass


def purchase_product(session: Session, product_id: int, quantity: int) -> Product:
    if quantity <= 0:
        raise ValueError("Кількість покупки повинна бути додатною")

    try:
        product = session.get(Product, product_id)
        if product is None:
            raise ValueError("Товар не знайдено")
        if product.quantity < quantity:
            raise InsufficientStockError(
                f"Недостатньо товару: доступно {product.quantity}, запитано {quantity}"
            )
        product.quantity -= quantity
        session.commit()
        session.refresh(product)
        return product
    except (InsufficientStockError, ValueError, SQLAlchemyError):
        session.rollback()
        raise
