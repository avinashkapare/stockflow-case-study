StockFlow Case Study Submission

Overview
This repository contains my submission for the StockFlow backend case study. The solution is divided into three parts. Part 1 covers code review and debugging of the product creation endpoint. Part 2 covers database design, constraints, indexes, and product questions. Part 3 covers the low stock alerts API implementation, assumptions, and edge case handling.

The implementation uses Flask, SQLAlchemy, and SQLite so it can run locally with minimal setup.

Repository Structure
app.py contains the Flask application and API endpoints.
models.py contains the SQLAlchemy models.
schema.sql contains the SQL schema definition.
seed.py seeds sample data for demo and testing.
requirements.txt contains Python dependencies.
part1_code_review.md contains the code review and corrected endpoint explanation.
part2_database_design.md contains the schema design and missing product questions.
part3_low_stock_api.md contains the endpoint assumptions, logic, and edge cases.
sample_response.json contains an example low stock response.
docs/architecture_notes.md contains tradeoffs and scalability notes.

Assumptions
SKU is unique across the entire platform.
Products belong to a company and may exist in multiple warehouses.
Inventory is tracked per product and warehouse.
Low stock thresholds are defined at the product type level, with optional per product overrides.
Recent sales activity means at least one sale in the last 30 days.
Days until stockout is estimated using average daily sales over the last 30 days.
If average daily sales is zero, days until stockout is returned as null.
The response includes the preferred supplier when available. If no preferred supplier exists, the first active supplier is returned.

Setup
Step 1. Create a virtual environment.
python -m venv venv

Step 2. Activate the virtual environment.
Windows PowerShell
venv\Scripts\Activate.ps1

Windows CMD
venv\Scripts\activate

macOS or Linux
source venv/bin/activate

Step 3. Install dependencies.
pip install -r requirements.txt

Step 4. Seed sample data.
python seed.py

Step 5. Run the app.
python app.py

The API starts on this address.
http://127.0.0.1:5000

Available Endpoints
Health check
GET /health

Create product
POST /api/products
Content-Type: application/json

Sample request body
{
  "company_id": 1,
  "name": "Widget A",
  "sku": "WID-001",
  "price": "19.99",
  "product_type_id": 1,
  "warehouse_id": 1,
  "initial_quantity": 25,
  "reorder_threshold": 20
}

Low stock alerts
GET /api/companies/<company_id>/alerts/low-stock

Example
GET /api/companies/1/alerts/low-stock

Example Response
See sample_response.json.

Notes for Reviewers
This submission focuses on transactional safety, correctness of the data model, production oriented validation, explicit assumptions where requirements were incomplete, and maintainable structure over unnecessary complexity.

If extended further, I would add authentication and authorization, pagination and filtering for alerts, idempotency for product creation, background jobs for alert caching and supplier notifications, and test coverage with pytest.
