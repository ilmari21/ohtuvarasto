import hmac
import math
import secrets

from flask import (
    Blueprint,
    Flask,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from varasto import Varasto

warehouse_pages = Blueprint("warehouse", __name__)


def create_app():
    application = Flask(__name__)
    application.secret_key = secrets.token_hex(32)
    application.extensions["warehouses"] = []
    application.extensions["next_warehouse_id"] = 1
    application.register_blueprint(warehouse_pages)
    return application


@warehouse_pages.before_app_request
def validate_csrf_token():
    if request.method == "POST":
        expected_token = session.get("_csrf_token", "")
        submitted_token = request.form.get("csrf_token", "")
        if not expected_token or not hmac.compare_digest(
            expected_token, submitted_token
        ):
            abort(400)


@warehouse_pages.app_context_processor
def inject_csrf_token():
    token = session.setdefault("_csrf_token", secrets.token_urlsafe(32))
    return {"csrf_token": token}


@warehouse_pages.get("/")
def index():
    return render_template(
        "index.html", warehouses=current_app.extensions["warehouses"]
    )


@warehouse_pages.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity = _positive_number(request.form.get("capacity", ""))
    if not name or capacity is None:
        flash("Enter a name and a capacity greater than zero.")
        return redirect(url_for("warehouse.index"))

    warehouse_id = current_app.extensions["next_warehouse_id"]
    current_app.extensions["warehouses"].append(
        {"id": warehouse_id, "name": name, "varasto": Varasto(capacity)}
    )
    current_app.extensions["next_warehouse_id"] += 1
    flash(f"Warehouse {name} created.")
    return redirect(url_for("warehouse.index"))


def _positive_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if math.isfinite(number) and number > 0:
        return number
    return None


def _change_inventory(warehouse_id, operation):
    warehouse = next(
        (
            item
            for item in current_app.extensions["warehouses"]
            if item["id"] == warehouse_id
        ),
        None,
    )
    if warehouse is None:
        abort(404)

    quantity = _positive_number(request.form.get("quantity", ""))
    if quantity is None:
        flash("Enter a quantity greater than zero.")
        return redirect(url_for("warehouse.index"))

    _apply_inventory_change(warehouse, quantity, operation)
    return redirect(url_for("warehouse.index"))


def _apply_inventory_change(warehouse, quantity, operation):
    if operation == "add":
        _apply_addition(warehouse, quantity)
    else:
        _apply_removal(warehouse, quantity)


def _apply_addition(warehouse, quantity):
    if warehouse["varasto"].lisaa_varastoon(quantity):
        flash(f"Added items to {warehouse['name']}.")
    else:
        flash(
            f"Not enough space in {warehouse['name']} "
            "to add those items."
        )


def _apply_removal(warehouse, quantity):
    if warehouse["varasto"].ota_varastosta(quantity) == quantity:
        flash(f"Removed items from {warehouse['name']}.")
    else:
        flash(
            f"Not enough items in {warehouse['name']} "
            "to remove that quantity."
        )


@warehouse_pages.post("/warehouses/<int:warehouse_id>/add")
def add_items(warehouse_id):
    return _change_inventory(warehouse_id, "add")


@warehouse_pages.post("/warehouses/<int:warehouse_id>/remove")
def remove_items(warehouse_id):
    return _change_inventory(warehouse_id, "remove")


if __name__ == "__main__":
    create_app().run()
