Part 1 Code Review and Debugging

Original Code
The original endpoint creates a product, commits it, then creates inventory and commits again.

Problems Identified

Problem 1
The product stores warehouse_id directly.
The requirement says a product can exist in multiple warehouses. Because of that, warehouse_id should not be a permanent field on the product record.
Production impact: teams may create duplicate products for the same SKU in different warehouses, which causes reporting and inventory inconsistencies.
Fix: keep warehouse specific quantity in the inventory table using product_id and warehouse_id.

Problem 2
There is no request validation.
The code reads values directly from the request body. Missing fields will raise errors.
Production impact: bad requests cause 500 errors instead of clean validation messages.
Fix: validate required fields and return 400 errors with clear messages.

Problem 3
Optional fields are not handled.
The prompt says some fields may be optional, but the code assumes everything is present.
Production impact: valid business requests may fail.
Fix: apply defaults for optional fields such as initial_quantity.

Problem 4
Price handling is unsafe.
The value is passed through without proper decimal validation.
Production impact: invalid values or rounding issues can affect financial calculations.
Fix: parse price as Decimal and store it as a numeric database type.

Problem 5
SKU uniqueness is not enforced.
The business rule says SKU must be unique across the platform.
Production impact: duplicate SKUs break warehouse, purchasing, and supplier workflows.
Fix: add a unique constraint in the database and check for conflicts in the endpoint.

Problem 6
There are two separate commits.
The product is committed before inventory is created.
Production impact: if the inventory insert fails, the system will have a product with no matching inventory record.
Fix: wrap both inserts inside one transaction.

Problem 7
There is no rollback or exception handling.
Production impact: database failures can leave the session in a broken state and create inconsistent data.
Fix: use try and except, rollback on failure, and return a meaningful error.

Problem 8
The warehouse is not validated.
Production impact: invalid warehouse references or cross company warehouse usage may occur.
Fix: verify that the warehouse exists and belongs to the same company.

Problem 9
There is no company scoping.
The platform is multi tenant, but the original code does not require company_id.
Production impact: missing tenant boundaries are risky in a B2B SaaS platform.
Fix: require company_id and validate related ownership.

Problem 10
initial_quantity is not validated.
Production impact: invalid or negative stock values may be saved.
Fix: default it to zero, require an integer, and reject negative numbers.

Problem 11
There is no audit trail for inventory changes.
Production impact: teams cannot investigate who changed stock or why.
Fix: create an inventory transaction record for the initial stock entry.

Problem 12
HTTP status codes are not correct.
Production impact: API clients lose clarity and integrations become harder to build.
Fix: return 201 on success, 400 for bad input, 404 for missing references, and 409 for uniqueness conflicts.

Corrected Version Summary
The corrected endpoint validates input, checks company and warehouse ownership, parses price safely, enforces SKU uniqueness, defaults optional values, writes product and inventory in one transaction, records an inventory transaction for the opening balance, and returns correct HTTP status codes.

Why the corrected version is better
It matches the business model, prevents partial writes, improves data quality, and behaves more safely in production.
