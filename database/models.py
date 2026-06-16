from datetime import date
from typing import Optional

from sqlalchemy import (
    String,
    Integer,
    Float,
    Text,
    Date,
    ForeignKey,
    Enum,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

import enum

from database import Base


class Role(enum.Enum):
    client = "Клиент"
    manager = "Менеджер"
    admin = "Администратор"


class OrderStatus(enum.Enum):
    new = "Новый"
    completed = "Завершен"


# =========================
# Пользователи
# =========================

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    full_name: Mapped[str] = mapped_column(String(255))
    login: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))

    role: Mapped[Role] = mapped_column(
        Enum(Role),
        default=Role.client
    )

    orders: Mapped[list["Order"]] = relationship(
        back_populates="user"
    )


# =========================
# Справочники
# =========================

class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)

    products: Mapped[list["Product"]] = relationship(
        back_populates="category"
    )


class Supplier(Base):
    __tablename__ = "suppliers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True)

    products: Mapped[list["Product"]] = relationship(
        back_populates="supplier"
    )


class Manufacturer(Base):
    __tablename__ = "manufacturers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True)

    products: Mapped[list["Product"]] = relationship(
        back_populates="manufacturer"
    )


class Unit(Base):
    __tablename__ = "units"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)

    products: Mapped[list["Product"]] = relationship(
        back_populates="unit"
    )


class PickUpPoint(Base):
    __tablename__ = "pickup_points"

    id: Mapped[int] = mapped_column(primary_key=True)

    address: Mapped[str] = mapped_column(String(255))

    orders: Mapped[list["Order"]] = relationship(
        back_populates="pickup_point"
    )


# =========================
# Товары
# =========================

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)

    article: Mapped[str] = mapped_column(
        String(100),
        unique=True
    )

    name: Mapped[str] = mapped_column(String(255))

    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )

    image_path: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )

    price: Mapped[float] = mapped_column(Float)

    stock_quantity: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    discount_percent: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id")
    )

    supplier_id: Mapped[int] = mapped_column(
        ForeignKey("suppliers.id")
    )

    manufacturer_id: Mapped[int] = mapped_column(
        ForeignKey("manufacturers.id")
    )

    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id")
    )

    category: Mapped["Category"] = relationship(
        back_populates="products"
    )

    supplier: Mapped["Supplier"] = relationship(
        back_populates="products"
    )

    manufacturer: Mapped["Manufacturer"] = relationship(
        back_populates="products"
    )

    unit: Mapped["Unit"] = relationship(
        back_populates="products"
    )

    order_items: Mapped[list["OrderItem"]] = relationship(
        back_populates="product"
    )

    def to_dict(self):
      return {
        "id": self.id,
        "article": self.article,
        "name": self.name,
        "description": self.description,
        "image_path": self.image_path,
        "price": self.price,
        "stock_quantity": self.stock_quantity,
        "discount_percent": self.discount_percent,
        "category_id": self.category_id,
        "category": self.category.name,
        "supplier_id": self.supplier_id,
        "supplier": self.supplier.name,
        "manufacturer_id": self.manufacturer_id,
        "manufacturer": self.manufacturer.name,
        "unit_id": self.unit_id,
        "unit": self.unit.name,
    }


# =========================
# Заказы
# =========================

class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)

    article: Mapped[str] = mapped_column(
        String(100),
        unique=True
    )

    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus),
        default=OrderStatus.new
    )

    order_date: Mapped[date] = mapped_column(Date)

    delivery_date: Mapped[Optional[date]] = mapped_column(
        Date,
        nullable=True
    )

    pickup_point_id: Mapped[int] = mapped_column(
        ForeignKey("pickup_points.id")
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    pickup_point: Mapped["PickUpPoint"] = relationship(
        back_populates="orders"
    )

    user: Mapped["User"] = relationship(
        back_populates="orders"
    )

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan"
    )


# =========================
# Состав заказа
# =========================

class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True)

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id")
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id")
    )

    quantity: Mapped[int] = mapped_column(Integer)

    order: Mapped["Order"] = relationship(
        back_populates="items"
    )

    product: Mapped["Product"] = relationship(
        back_populates="order_items"
    )

# @startuml

# class User {
#     id: int
#     full_name: string
#     login: string
#     password_hash: string
#     role: Role
# }

# class Product {
#     id: int
#     article: string
#     name: string
#     description: string
#     image_path: string
#     price: float
#     stock_quantity: int
#     discount_percent: int
# }

# class Category {
#     id: int
#     name: string
# }

# class Supplier {
#     id: int
#     name: string
# }

# class Manufacturer {
#     id: int
#     name: string
# }

# class Unit {
#     id: int
#     name: string
# }

# class PickUpPoint {
#     id: int
#     address: string
# }

# class Order {
#     id: int
#     article: string
#     status: OrderStatus
#     order_date: date
#     delivery_date: date
# }

# class OrderItem {
#     id: int
#     quantity: int
# }

# enum Role {
#     client
#     manager
#     admin
# }

# enum OrderStatus {
#     new
#     completed
# }

# ' =======================
# ' Relationships
# ' =======================

# User "1" -- "many" Order

# Order "1" -- "many" OrderItem
# Product "1" -- "many" OrderItem

# Category "1" -- "many" Product
# Supplier "1" -- "many" Product
# Manufacturer "1" -- "many" Product
# Unit "1" -- "many" Product

# PickUpPoint "1" -- "many" Order

# User --> Role
# Order --> OrderStatus

# @enduml