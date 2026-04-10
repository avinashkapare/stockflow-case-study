Part 2 Database Design

Overview
The schema is designed for a multi tenant inventory management platform where companies can have multiple warehouses, products can exist in multiple warehouses, suppliers can provide products, inventory changes must be tracked, and some products can be bundles made of other products.

Main Tables

companies
id as integer primary key
name as text
created_at as timestamp
updated_at as timestamp

warehouses
id as integer primary key
company_id as foreign key to companies.id
name as text
location as text
is_active as boolean
created_at as timestamp
updated_at as timestamp

product_types
id as integer primary key
name as text
low_stock_threshold as integer
created_at as timestamp
updated_at as timestamp

products
id as integer primary key
company_id as foreign key to companies.id
product_type_id as foreign key to product_types.id
name as text
sku as text
price as numeric with two decimal places
reorder_threshold as integer nullable
is_bundle as boolean
is_active as boolean
created_at as timestamp
updated_at as timestamp

inventory
id as integer primary key
product_id as foreign key to products.id
warehouse_id as foreign key to warehouses.id
quantity as integer
created_at as timestamp
updated_at as timestamp

inventory_transactions
id as integer primary key
inventory_id as foreign key to inventory.id
product_id as foreign key to products.id
warehouse_id as foreign key to warehouses.id
change_type as text
quantity_delta as integer
reference_type as text nullable
reference_id as integer nullable
notes as text nullable
created_at as timestamp

suppliers
id as integer primary key
name as text
contact_email as text
phone as text nullable
is_active as boolean
created_at as timestamp
updated_at as timestamp

company_suppliers
id as integer primary key
company_id as foreign key to companies.id
supplier_id as foreign key to suppliers.id
account_number as text nullable
created_at as timestamp
updated_at as timestamp

product_suppliers
id as integer primary key
product_id as foreign key to products.id
supplier_id as foreign key to suppliers.id
supplier_sku as text nullable
lead_time_days as integer nullable
is_preferred as boolean
created_at as timestamp
updated_at as timestamp

bundle_components
id as integer primary key
bundle_product_id as foreign key to products.id
component_product_id as foreign key to products.id
quantity as integer
created_at as timestamp
updated_at as timestamp

sales
id as integer primary key
company_id as foreign key to companies.id
warehouse_id as foreign key to warehouses.id
sold_at as timestamp
created_at as timestamp
updated_at as timestamp

sale_items
id as integer primary key
sale_id as foreign key to sales.id
product_id as foreign key to products.id
quantity as integer
created_at as timestamp
updated_at as timestamp

Relationships
One company can have many warehouses.
One company can have many products.
One product can exist in many warehouses through the inventory table.
One inventory record can have many inventory transactions.
A company can work with many suppliers.
A product can have many suppliers.
A bundle product can contain many component products.
One sale can have many sale items.
One product can appear in many sale items.

Constraints and Indexes
SKU should be unique across the platform.
The combination of product_id and warehouse_id in inventory should be unique.
Quantity in inventory should not be negative.
Quantity in bundle_components should be greater than zero.
Indexes should exist on products.sku, inventory.product_id, inventory.warehouse_id, inventory_transactions.created_at, sales.sold_at, and sale_items.product_id.

Why these choices were made
Products and warehouses have a many to many relationship, so inventory must be separate from products.
Inventory transactions are required for audit history and stock movement tracking.
Product suppliers are separate because one product may have multiple suppliers and one supplier may support many products.
Bundle components are separate so a bundle can be built from multiple child products.
Sales and sale items are included because the low stock alert rule depends on recent sales activity.

Questions for the product team
Should SKU be globally unique or unique only within a company.
Can a product be shared across companies.
Should low stock alerts be warehouse specific or combined across all warehouses.
What does recent sales activity mean exactly, such as 7, 30, or 90 days.
Should the threshold come only from product type or allow per product overrides.
Can a product have more than one preferred supplier.
Should suppliers be global records or company specific records.
How should bundle inventory work when a component is out of stock.
Do returns and cancellations affect sales velocity.
Should reserved stock, incoming purchase orders, or transfer stock be included in available quantity.
