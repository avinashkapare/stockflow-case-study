Architecture Notes

Why Flask and SQLAlchemy were chosen
Flask keeps the project simple and focused on business logic for a take home task. SQLAlchemy makes the data model clear and close to a real Python backend.

Tradeoffs
SQLite was used for local simplicity. In production, PostgreSQL would be a better choice because it handles concurrency and indexing more strongly.
The app is intentionally compact. In production, the code would likely be split into routes, services, repositories, validators, and serializers.
The low stock calculation uses a simple average daily sales model. It is easy to explain, but a production system could also include seasonality, lead time, open purchase orders, reservations, and safety stock.

Scalability Considerations
Add pagination and filtering to the alerts endpoint for companies with many warehouses and products.
Precompute sales velocity each day instead of recalculating it on every request for large datasets.
Cache or materialize low stock alert candidates if the endpoint becomes high traffic.
Add background jobs for supplier notifications or purchasing alerts.
Partition inventory transaction history if the platform grows significantly.

Security and Multi Tenancy
The demo does not include authentication.
In production, every request should be authenticated and authorized for the correct tenant.
Company scoping should be enforced through the authenticated tenant context, not only by route parameters.

Testing to add later
Validation tests for product creation.
Transaction rollback tests.
Duplicate SKU tests.
Low stock endpoint tests for no recent sales, supplier selection, threshold overrides, multi warehouse cases, and missing company cases.
