from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

from flask import Flask, jsonify, request
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from models import (
    db,
    Company,
    Warehouse,
    Product,
    Inventory,
    Supplier,
    ProductSupplier,
    Sale,
)

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///stockflow.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


@app.route("/", methods=["GET"])
def home():
    return jsonify(
        {
            "message": "StockFlow API is running",
            "available_endpoints": [
                "/health",
                "/api/products",
                "/api/companies/1/alerts/low-stock",
            ],
        }
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


def parse_decimal(value, field_name):
    try:
        decimal_value = Decimal(str(value))
        if decimal_value < 0:
            raise ValueError(f"{field_name} must be non-negative")
        return decimal_value
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid value for {field_name}")


@app.route("/api/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True) or {}

    required_fields = ["name", "sku", "price", "company_id"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return (
            jsonify(
                {
                    "error": "Missing required fields",
                    "missing_fields": missing_fields,
                }
            ),
            400,
        )

    try:
        price = parse_decimal(data.get("price"), "price")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    initial_quantity = data.get("initial_quantity", 0)
    warehouse_id = data.get("warehouse_id")

    try:
        initial_quantity = int(initial_quantity)
        if initial_quantity < 0:
            return jsonify({"error": "initial_quantity must be non-negative"}), 400
    except (TypeError, ValueError):
        return jsonify({"error": "initial_quantity must be an integer"}), 400

    company = Company.query.get(data["company_id"])
    if not company:
        return jsonify({"error": "Company not found"}), 404

    if warehouse_id is not None:
        warehouse = Warehouse.query.filter_by(
            id=warehouse_id, company_id=data["company_id"]
        ).first()
        if not warehouse:
            return jsonify({"error": "Warehouse not found for this company"}), 404

    existing_product = Product.query.filter_by(sku=data["sku"]).first()
    if existing_product:
        return jsonify({"error": "SKU must be unique across the platform"}), 409

    try:
        product = Product(
            company_id=data["company_id"],
            name=data["name"].strip(),
            sku=data["sku"].strip(),
            price=price,
            product_type=data.get("product_type", "standard"),
            low_stock_threshold=data.get("low_stock_threshold", 10),
            is_bundle=bool(data.get("is_bundle", False)),
        )

        db.session.add(product)
        db.session.flush()

        inventory = None
        if warehouse_id is not None:
            inventory = Inventory(
                product_id=product.id,
                warehouse_id=warehouse_id,
                quantity=initial_quantity,
            )
            db.session.add(inventory)

        db.session.commit()

        return (
            jsonify(
                {
                    "message": "Product created",
                    "product_id": product.id,
                    "inventory_created": inventory is not None,
                }
            ),
            201,
        )

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Database integrity error"}), 409
    except Exception as exc:
        db.session.rollback()
        return jsonify({"error": "Unexpected server error", "details": str(exc)}), 500


@app.route("/api/companies/<int:company_id>/alerts/low-stock", methods=["GET"])
def low_stock_alerts(company_id):
    company = Company.query.get(company_id)
    if not company:
        return jsonify({"error": "Company not found"}), 404

    recent_days = 30
    recent_cutoff = datetime.utcnow() - timedelta(days=recent_days)

    alerts = []

    inventories = (
        db.session.query(Inventory)
        .join(Warehouse, Inventory.warehouse_id == Warehouse.id)
        .join(Product, Inventory.product_id == Product.id)
        .filter(Warehouse.company_id == company_id)
        .all()
    )

    for inventory in inventories:
        product = inventory.product
        warehouse = inventory.warehouse

        if not product or not warehouse:
            continue

        recent_sales_count = (
            db.session.query(func.count(Sale.id))
            .filter(
                Sale.product_id == product.id,
                Sale.warehouse_id == warehouse.id,
                Sale.sold_at >= recent_cutoff,
            )
            .scalar()
        )

        if recent_sales_count == 0:
            continue

        threshold = product.low_stock_threshold or 10
        if inventory.quantity >= threshold:
            continue

        total_units_sold = (
            db.session.query(func.coalesce(func.sum(Sale.quantity), 0))
            .filter(
                Sale.product_id == product.id,
                Sale.warehouse_id == warehouse.id,
                Sale.sold_at >= recent_cutoff,
            )
            .scalar()
        )

        average_daily_sales = float(total_units_sold) / recent_days if total_units_sold else 0

        if average_daily_sales > 0:
            days_until_stockout = int(inventory.quantity / average_daily_sales)
        else:
            days_until_stockout = None

        preferred_supplier_link = (
            ProductSupplier.query.filter_by(product_id=product.id)
            .order_by(ProductSupplier.is_preferred.desc(), ProductSupplier.id.asc())
            .first()
        )

        supplier_data = None
        if preferred_supplier_link and preferred_supplier_link.supplier:
            supplier = preferred_supplier_link.supplier
            supplier_data = {
                "id": supplier.id,
                "name": supplier.name,
                "contact_email": supplier.contact_email,
            }

        alerts.append(
            {
                "product_id": product.id,
                "product_name": product.name,
                "sku": product.sku,
                "warehouse_id": warehouse.id,
                "warehouse_name": warehouse.name,
                "current_stock": inventory.quantity,
                "threshold": threshold,
                "days_until_stockout": days_until_stockout,
                "supplier": supplier_data,
            }
        )

    alerts.sort(
        key=lambda item: (
            item["days_until_stockout"] is None,
            item["days_until_stockout"] if item["days_until_stockout"] is not None else 999999,
            item["current_stock"],
        )
    )

    return jsonify({"alerts": alerts, "total_alerts": len(alerts)}), 200

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)