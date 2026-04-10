from datetime import datetime, timedelta
from app import app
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

def seed_data():
    # Clear existing data
    db.drop_all()
    db.create_all()

    # Create company
    company = Company(name="Demo Company")
    db.session.add(company)
    db.session.commit()

    # Create warehouses
    warehouse1 = Warehouse(name="Main Warehouse", company_id=company.id)
    warehouse2 = Warehouse(name="Secondary Warehouse", company_id=company.id)

    db.session.add_all([warehouse1, warehouse2])
    db.session.commit()

    # Create products
    product1 = Product(
        name="Widget A",
        sku="WID-001",
        price=100,
        company_id=company.id,
        product_type="standard",
        low_stock_threshold=20,
    )

    product2 = Product(
        name="Widget B",
        sku="WID-002",
        price=200,
        company_id=company.id,
        product_type="standard",
        low_stock_threshold=15,
    )

    product3 = Product(
        name="Widget C",
        sku="WID-003",
        price=300,
        company_id=company.id,
        product_type="standard",
        low_stock_threshold=10,
    )

    db.session.add_all([product1, product2, product3])
    db.session.commit()

    # Create inventory
    inventory1 = Inventory(
        product_id=product1.id,
        warehouse_id=warehouse1.id,
        quantity=5   # low stock
    )

    inventory2 = Inventory(
        product_id=product2.id,
        warehouse_id=warehouse1.id,
        quantity=50  # not low
    )

    inventory3 = Inventory(
        product_id=product3.id,
        warehouse_id=warehouse2.id,
        quantity=3   # low stock
    )

    db.session.add_all([inventory1, inventory2, inventory3])
    db.session.commit()

    # Create supplier
    supplier = Supplier(
        name="Supplier Corp",
        contact_email="orders@supplier.com"
    )

    db.session.add(supplier)
    db.session.commit()

    # Link supplier to products
    ps1 = ProductSupplier(
        product_id=product1.id,
        supplier_id=supplier.id,
        is_preferred=True
    )

    ps2 = ProductSupplier(
        product_id=product3.id,
        supplier_id=supplier.id,
        is_preferred=True
    )

    db.session.add_all([ps1, ps2])
    db.session.commit()

    # Create recent sales (last 30 days)
    now = datetime.utcnow()

    sales = [
        Sale(
            product_id=product1.id,
            warehouse_id=warehouse1.id,
            quantity=2,
            sold_at=now - timedelta(days=2)
        ),
        Sale(
            product_id=product1.id,
            warehouse_id=warehouse1.id,
            quantity=3,
            sold_at=now - timedelta(days=5)
        ),
        Sale(
            product_id=product3.id,
            warehouse_id=warehouse2.id,
            quantity=1,
            sold_at=now - timedelta(days=1)
        ),
    ]

    db.session.add_all(sales)
    db.session.commit()

    print("Database seeded successfully!")


if __name__ == "__main__":
    with app.app_context():
        seed_data()