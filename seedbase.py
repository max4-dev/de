from sqlalchemy import select
from werkzeug.security import generate_password_hash

from database import SessionLocal
from database.models import (
    User,
    Role,
    Category,
    Supplier,
    Manufacturer,
    Unit,
    PickUpPoint
)


def seed_base():
    db = SessionLocal()

    try:
        if db.scalar(select(User.id)):
            return

        db.add_all([
            User(
                full_name="Администратор",
                login="admin",
                password_hash=generate_password_hash("admin"),
                role=Role.admin
            ),
            User(
                full_name="Менеджер",
                login="manager",
                password_hash=generate_password_hash("manager"),
                role=Role.manager
            ),
            User(
                full_name="Клиент",
                login="client",
                password_hash=generate_password_hash("client"),
                role=Role.client
            )
        ])

        db.add_all([
            Category(name="Учебники"),
            Category(name="Художественная литература"),
            Category(name="Детские книги")
        ])

        db.add_all([
            Supplier(name="ООО Книги"),
            Supplier(name="Мир Книг")
        ])

        db.add_all([
            Manufacturer(name="Эксмо"),
            Manufacturer(name="АСТ")
        ])

        db.add_all([
            Unit(name="шт.")
        ])

        db.add_all([
            PickUpPoint(
                address="г. Москва, ул. Ленина, д.1"
            ),
            PickUpPoint(
                address="г. Москва, ул. Гагарина, д.5"
            )
        ])

        db.commit()

    finally:
        db.close()