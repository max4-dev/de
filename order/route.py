from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from sqlalchemy import select

from database.models import (
    OrderItem
)

from database import SessionLocal
from database.models import (
    Order,
    User,
    PickUpPoint,
    OrderStatus
)

from auth.decorators import (
    login_required,
    roles_required
)

order_bp = Blueprint(
    "order",
    __name__,
    url_prefix="/orders"
)

@order_bp.route("/")
@login_required
@roles_required(
    "manager",
    "admin"
)
def get_all():
    db = SessionLocal()

    try:
        orders = db.scalars(
            select(Order)
        ).all()

        return render_template(
            "orders.html",
            orders=orders
        )

    finally:
        db.close()

@order_bp.route("/create")
@login_required
@roles_required("admin")
def create_page():
    db = SessionLocal()

    try:
        return render_template(
            "order_form.html",
            order=None,
            users=db.scalars(
                select(User)
            ).all(),
            pickup_points=db.scalars(
                select(PickUpPoint)
            ).all(),
            statuses=list(OrderStatus)
        )

    finally:
        db.close()

@order_bp.route(
    "/create",
    methods=["POST"]
)
@login_required
@roles_required("admin")
def create():
    db = SessionLocal()

    try:
        order = Order(
            article=request.form["article"],
            status=OrderStatus[
                request.form["status"]
            ],
            order_date=datetime.strptime(
                request.form["order_date"],
                "%Y-%m-%d"
            ).date(),
            delivery_date=datetime.strptime(
                request.form["delivery_date"],
                "%Y-%m-%d"
            ).date()
            if request.form.get(
                "delivery_date"
            )
            else None,
            pickup_point_id=int(
                request.form[
                    "pickup_point_id"
                ]
            ),
            user_id=int(
                request.form[
                    "user_id"
                ]
            )
        )

        db.add(order)

        db.commit()

        flash(
            "Заказ создан"
        )

        return redirect(
            url_for(
                "order.get_all"
            )
        )

    finally:
        db.close()

@order_bp.route(
    "/<int:id>/edit"
)
@login_required
@roles_required("admin")
def edit_page(id):
    db = SessionLocal()

    try:
        order = db.get(
            Order,
            id
        )

        if not order:
            return redirect(
                url_for(
                    "order.get_all"
                )
            )

        return render_template(
            "order_form.html",
            order=None,
            users=db.scalars(
                select(User)
            ).all(),
            pickup_points=db.scalars(
                select(PickUpPoint)
            ).all(),
            statuses=list(OrderStatus)
        )

    finally:
        db.close()

@order_bp.route(
    "/<int:id>/edit",
    methods=["POST"]
)
@login_required
@roles_required("admin")
def edit(id):
    db = SessionLocal()

    try:
        order = db.get(
            Order,
            id
        )

        if not order:
            return redirect(
                url_for(
                    "order.get_all"
                )
            )

        order.article = request.form[
            "article"
        ]

        order.status = OrderStatus[
            request.form["status"]
        ]

        order.order_date = (
            datetime.strptime(
                request.form[
                    "order_date"
                ],
                "%Y-%m-%d"
            ).date()
        )

        order.delivery_date = (
            datetime.strptime(
                request.form[
                    "delivery_date"
                ],
                "%Y-%m-%d"
            ).date()
            if request.form.get(
                "delivery_date"
            )
            else None
        )

        order.user_id = int(
            request.form[
                "user_id"
            ]
        )

        order.pickup_point_id = int(
            request.form[
                "pickup_point_id"
            ]
        )

        db.commit()

        flash(
            "Заказ обновлен"
        )

        return redirect(
            url_for(
                "order.get_all"
            )
        )

    finally:
        db.close()


@order_bp.route(
    "/<int:id>/delete"
)
@login_required
@roles_required("admin")
def delete(id):
    db = SessionLocal()

    try:
        order = db.get(
            Order,
            id
        )

        if not order:
            return redirect(
                url_for(
                    "order.get_all"
                )
            )

        db.delete(order)

        db.commit()

        flash(
            "Заказ удален"
        )

        return redirect(
            url_for(
                "order.get_all"
            )
        )

    finally:
        db.close()