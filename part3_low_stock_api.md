Part 3 API Implementation for Low Stock Alerts

Endpoint
GET /api/companies/{company_id}/alerts/low-stock

Business Rules Implemented
The endpoint finds active products for a company across all its warehouses.
It checks sales activity during the last 30 days.
It removes products that had no recent sales.
It calculates the threshold using product.reorder_threshold when available, otherwise product_type.low_stock_threshold.
It returns only warehouse inventory rows where current stock is below threshold.
It includes supplier information for reordering, using the preferred supplier first.
It estimates days until stockout using current stock divided by average daily sales over 30 days.

Assumptions
Recent sales activity means at least one sale in the last 30 days.
Alerts are warehouse specific.
Threshold is determined by product type unless the product has its own override.
Only active products and active suppliers are considered.
Current stock means quantity stored in the inventory table.
Reserved stock, incoming purchase orders, and in transit transfers are not included because the requirement did not define them.

Implementation Summary
The implementation first checks whether the company exists.
It loads inventory rows joined with product and warehouse records for that company.
It calculates recent units sold per product and warehouse over the last 30 days.
It builds a supplier lookup table, preferring suppliers marked as preferred.
It loops through inventory rows and skips items with no recent sales.
It calculates the threshold for each row.
It returns an alert only when quantity is below threshold.
It calculates days until stockout using recent sales velocity. If the average daily sales value is zero, the stockout value is returned as null.
It sorts alerts by the nearest expected stockout first.

Edge Cases Considered
If the company does not exist, the endpoint returns 404.
If the company has no inventory, the endpoint returns an empty alerts list.
If a product has no recent sales, it does not create an alert.
If a product has no linked supplier, supplier is returned as null.
If daily sales are zero, days until stockout is null.
If a product has multiple suppliers, the preferred supplier is selected first.
If a product has a specific threshold override, that value is used instead of the product type default.
Each warehouse is evaluated separately because stock and demand can differ by location.

Why this approach is good
The endpoint is practical for real inventory operations. It works for multi warehouse companies, reduces noisy alerts by requiring recent sales activity, includes supplier data so the response is actionable, and clearly documents assumptions where requirements were incomplete.
