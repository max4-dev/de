from pathlib import Path

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from sqlalchemy import (
    select,
    or_
)

from werkzeug.utils import secure_filename

from database import SessionLocal
from database.models import (
    Product,
    Category,
    Supplier,
    Manufacturer,
    Unit,
    OrderItem
)

from auth.decorators import (
    login_required,
    roles_required
)

from config import ALLOWED_EXTENSIONS


product_bp = Blueprint(
    "product",
    __name__,
    url_prefix="/products"
)


@product_bp.route("/")
@login_required
def get_all():
    db = SessionLocal()

    try:
        query = (
            select(Product)
            .join(Product.category)
            .join(Product.supplier)
            .join(Product.manufacturer)
            .join(Product.unit)
        )

        search = request.args.get(
            "search",
            ""
        ).strip()

        discount = request.args.get(
            "discount",
            ""
        )

        sort = request.args.get(
            "sort",
            ""
        )

        if search:
            pattern = f"%{search}%"

            query = query.where(
                or_(
                    Product.article.ilike(pattern),
                    Product.name.ilike(pattern),
                    Product.description.ilike(pattern),

                    Category.name.ilike(pattern),
                    Supplier.name.ilike(pattern),
                    Manufacturer.name.ilike(pattern),
                    Unit.name.ilike(pattern)
                )
            )

        if discount == "0-12.99":
            query = query.where(
                Product.discount_percent < 13
            )

        elif discount == "13-16.99":
            query = query.where(
                Product.discount_percent >= 13,
                Product.discount_percent < 17
            )

        elif discount == "17+":
            query = query.where(
                Product.discount_percent >= 17
            )

        if sort == "price_asc":
            query = query.order_by(
                Product.price.asc()
            )

        elif sort == "price_desc":
            query = query.order_by(
                Product.price.desc()
            )

        elif sort == "count_asc":
            query = query.order_by(
                Product.stock_quantity.asc()
            )

        elif sort == "count_desc":
            query = query.order_by(
                Product.stock_quantity.desc()
            )

        products = db.scalars(
            query
        ).all()

        return render_template(
            "products.html",
            products=products,
            search=search,
            discount=discount,
            sort=sort
        )

    finally:
        db.close()


@product_bp.route("/create")
@login_required
@roles_required("admin")
def create_page():
    db = SessionLocal()

    try:
        return render_template(
            "product_form.html",
            product=None,
            categories=db.scalars(
                select(Category)
            ).all(),
            suppliers=db.scalars(
                select(Supplier)
            ).all(),
            manufacturers=db.scalars(
                select(Manufacturer)
            ).all(),
            units=db.scalars(
                select(Unit)
            ).all()
        )

    finally:
        db.close()


@product_bp.route("/create", methods=["POST"])
@login_required
@roles_required("admin")
def create():
    db = SessionLocal()

    try:
        product = Product(
            article=request.form["article"],
            name=request.form["name"],
            description=request.form.get(
                "description"
            ),
            price=float(
                request.form["price"]
            ),
            stock_quantity=int(
                request.form["stock_quantity"]
            ),
            discount_percent=int(
                request.form["discount_percent"]
            ),
            category_id=int(
                request.form["category_id"]
            ),
            supplier_id=int(
                request.form["supplier_id"]
            ),
            manufacturer_id=int(
                request.form["manufacturer_id"]
            ),
            unit_id=int(
                request.form["unit_id"]
            ),
            image_path=_save_image(
                request.files.get("image")
            )
        )

        db.add(product)

        db.commit()

        flash(
            "Товар добавлен"
        )

        return redirect(
            url_for(
                "product.get_all"
            )
        )

    finally:
        db.close()


@product_bp.route("/<int:id>/edit")
@login_required
@roles_required("admin")
def edit_page(id):
    db = SessionLocal()

    try:
        product = db.get(
            Product,
            id
        )

        if not product:
            return redirect(
                url_for(
                    "product.get_all"
                )
            )

        return render_template(
            "product_form.html",
            product=product,
            categories=db.scalars(
                select(Category)
            ).all(),
            suppliers=db.scalars(
                select(Supplier)
            ).all(),
            manufacturers=db.scalars(
                select(Manufacturer)
            ).all(),
            units=db.scalars(
                select(Unit)
            ).all()
        )

    finally:
        db.close()


@product_bp.route("/<int:id>/edit", methods=["POST"])
@login_required
@roles_required("admin")
def edit(id):
    db = SessionLocal()

    try:
        product = db.get(
            Product,
            id
        )

        if not product:
            return redirect(
                url_for(
                    "product.get_all"
                )
            )

        image = request.files.get(
            "image"
        )

        if image:
            old_image = product.image_path

            new_image = _save_image(
                image
            )

            if old_image:
                old_file = (
                    Path(
                        current_app.root_path
                    )
                    / "static"
                    / old_image
                )

                if old_file.exists():
                    old_file.unlink()

            product.image_path = new_image

        product.article = request.form[
            "article"
        ]

        product.name = request.form[
            "name"
        ]

        product.description = request.form.get(
            "description"
        )

        product.price = float(
            request.form["price"]
        )

        product.stock_quantity = int(
            request.form["stock_quantity"]
        )

        product.discount_percent = int(
            request.form["discount_percent"]
        )

        product.category_id = int(
            request.form["category_id"]
        )

        product.supplier_id = int(
            request.form["supplier_id"]
        )

        product.manufacturer_id = int(
            request.form["manufacturer_id"]
        )

        product.unit_id = int(
            request.form["unit_id"]
        )

        db.commit()

        flash(
            "Товар изменен"
        )

        return redirect(
            url_for(
                "product.get_all"
            )
        )

    finally:
        db.close()


@product_bp.route("/<int:id>/delete")
@login_required
@roles_required("admin")
def delete(id):
    db = SessionLocal()

    try:
        product = db.get(
            Product,
            id
        )

        if not product:
            return redirect(
                url_for(
                    "product.get_all"
                )
            )

        exists = db.scalar(
            select(OrderItem.id)
            .where(
                OrderItem.product_id == id
            )
            .limit(1)
        )

        if exists:
            flash(
                "Товар присутствует в заказах"
            )

            return redirect(
                url_for(
                    "product.get_all"
                )
            )

        db.delete(product)

        db.commit()

        flash(
            "Товар удален"
        )

        return redirect(
            url_for(
                "product.get_all"
            )
        )

    finally:
        db.close()


def _allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(
            ".",
            1
        )[1].lower()
        in ALLOWED_EXTENSIONS
    )


def _save_image(file):
    if not file:
        return None

    if not file.filename:
        return None

    if not _allowed_file(
        file.filename
    ):
        return None

    filename = secure_filename(
        file.filename
    )

    upload_dir = (
        Path(
            current_app.root_path
        )
        / "static"
        / "images"
        / "products"
    )

    upload_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    path = upload_dir / filename

    file.save(path)

    return (
        f"images/products/{filename}"
    )