from decimal import Decimal
from sqlalchemy import select

from database import engine, SessionLocal
from models import Base, Product


def add_products():
    with SessionLocal() as session:
        existing_names = set(
            session.scalars(select(Product.name)).all()
        )

        sample_products = [
            Product(name="Laptop", price=45000, stock=10),
            Product(name="Keyboard", price=1500, stock=25),
            Product(name="Mouse", price=500, stock=50),
            Product(name="Monitor", price=12000, stock=15),
            Product(name="Headphone", price=2000, stock=30),
        ]

        for product in sample_products:
            if product.name not in existing_names:
                session.add(product)

        session.commit()


def list_products():
    with SessionLocal() as session:
        products = session.scalars(
            select(Product).order_by(Product.id)
        ).all()

        for p in products:
            print(
                f"ID={p.id}, "
                f"Name={p.name}, "
                f"Price={p.price}, "
                f"Stock={p.stock}"
            )


def search_products(max_price):
    with SessionLocal() as session:
        products = session.scalars(
            select(Product).where(Product.price < max_price)
        ).all()

        print(f"\nProducts below {max_price}")

        for p in products:
            print(
                f"ID={p.id}, "
                f"Name={p.name}, "
                f"Price={p.price}"
            )


def create_product(name, price, stock):
    with SessionLocal() as session:

        existing_product = session.scalar(
            select(Product).where(Product.name == name)
        )

        if existing_product:
            print(f"{name} already exists.")
            return existing_product.id

        product = Product(
            name=name,
            price=price,
            stock=stock
        )

        session.add(product)
        session.commit()
        session.refresh(product)

        print(f"{name} created successfully.")

        return product.id


def get_product_id(name):
    with SessionLocal() as session:

        product_id = session.scalar(
            select(Product.id).where(Product.name == name)
        )

        if product_id is None:
            raise ValueError(
                f"Product not found: {name}"
            )

        return product_id


def update_price(product_id, new_price):
    with SessionLocal() as session:

        product = session.get(
            Product,
            product_id
        )

        if product is None:
            print("Product not found")
            return

        product.price = new_price

        session.commit()

        print(
            f"{product.name} price updated "
            f"to {product.price}"
        )


def delete_product(product_id):
    with SessionLocal() as session:

        product = session.get(
            Product,
            product_id
        )

        if product is None:
            print("Product not found")
            return

        product_name = product.name

        session.delete(product)
        session.commit()

        print(
            f"{product_name} deleted"
        )


def purchase_product(
    product_id,
    quantity,
    simulate_failure=False
):
    with SessionLocal() as session:

        try:
            product = session.get(
                Product,
                product_id
            )

            if product is None:
                raise ValueError(
                    "Product not found"
                )

            if quantity <= 0:
                raise ValueError(
                    "Invalid quantity"
                )

            if product.stock < quantity:
                raise ValueError(
                    "Insufficient stock"
                )

            old_stock = product.stock

            product.stock -= quantity

            session.flush()

            if simulate_failure:
                raise RuntimeError(
                    "Simulated system failure"
                )

            session.commit()

            print(
                f"Purchased {quantity} "
                f"{product.name}(s). "
                f"Stock: {old_stock} -> {product.stock}"
            )

        except Exception as error:

            session.rollback()

            print(
                f"Transaction failed: {error}"
            )


def main():

    Base.metadata.create_all(engine)

    print("Database Ready")

    add_products()

    print("\n===== INITIAL INVENTORY =====")
    list_products()

    search_products(
        Decimal("3000")
    )

    create_product(
        "Printer",
        Decimal("8000"),
        12
    )

    keyboard_id = get_product_id(
        "Keyboard"
    )

    update_price(
        keyboard_id,
        Decimal("1200")
    )

    laptop_id = get_product_id(
        "Laptop"
    )

    purchase_product(
        laptop_id,
        3
    )

    purchase_product(
        laptop_id,
        20
    )

    purchase_product(
        laptop_id,
        2,
        simulate_failure=True
    )

    print("\n===== FINAL INVENTORY =====")
    list_products()


if __name__ == "__main__":
    main()