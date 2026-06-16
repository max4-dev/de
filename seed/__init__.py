import random
from datetime import date

from database import SessionLocal
from database.models import (
    Category,
    Order,
    OrderItem,
    OrderStatus,
    PickUpPoint,
    Product,
    Role,
    Supplier,
    User,
)
from seed.data import ORDERS, PICKUP_POINTS, PRODUCTS, ROLE_ALIASES, USERS


def parse_date(value: str) -> date | None:
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return None


def get_or_create(session, model, name: str):
    instance = session.query(model).filter_by(name=name).first()
    if instance is None:
        instance = model(name=name)
        session.add(instance)
        session.flush()
    return instance


def seed() -> None:
    with SessionLocal() as session:
        if session.query(User).first():
            return

        users_by_name = {}
        for row in USERS:
            role_key = ROLE_ALIASES[row["role"]]
            user = User(
                name=row["full_name"],
                login=row["login"],
                password=row["password"],
                role=Role[role_key],
            )
            session.add(user)
            users_by_name[row["full_name"]] = user
        session.flush()

        pickup_points = [PickUpPoint(address=addr) for addr in PICKUP_POINTS]
        session.add_all(pickup_points)
        session.flush()

        products_by_article = {}
        for row in PRODUCTS:
            category = get_or_create(session, Category, row["category"])
            supplier = get_or_create(session, Supplier, row["supplier"])

            product = Product(
                article=row["article"],
                name=row["name"],
                description=row["description"] or None,
                manufacturer=row["manufacturer"],
                unit=row["unit"],
                price=row["price"],
                available_count=row["stock"],
                sale_percent=float(row["discount"]),
                image=row["photo"],
                category=category,
                supplier=supplier,
            )
            session.add(product)
            products_by_article[row["article"]] = product
        session.flush()

        all_products = list(products_by_article.values())

        for row in ORDERS:
            order_date = parse_date(row["order_date"])
            if order_date is None:
                continue

            point_index = max(0, min(row["pickup_index"] - 1, len(pickup_points) - 1))
            client = users_by_name.get(row["client"]) or next(iter(users_by_name.values()))

            order = Order(
                id=row["id"],
                article=str(row["pickup_code"]),
                order_date=order_date,
                delivery_date=parse_date(row["delivery_date"]),
                pick_up_point=pickup_points[point_index],
                user=client,
                status=OrderStatus.completed if row["status"] == "Завершен" else OrderStatus.new,
            )
            session.add(order)
            session.flush()

            if all_products:
                for product in random.sample(all_products, k=min(3, len(all_products))):
                    session.add(
                        OrderItem(order=order, product=product, quantity=random.randint(1, 3))
                    )

        session.commit()