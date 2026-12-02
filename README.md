## Coffee Shop Management System

Streamlit CRUD application using Python DB-API with the same `coffee_orders` table from Lab 9.

## Table structure
`coffee_orders(order_id, customer_name, coffee_name, quantity, unit_price, category)`

## Run locally in VS Code
1. Open this folder in VS Code.
2. Open Terminal > New Terminal.
3. (Recommended) Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Copy your Lab 9 `coffee_shop_lab9.db` file into this folder to reuse its SQLite records.
6. Start MySQL Server for MySQL testing. Use the Lab 9 database `coffee_shop_lab9`.
7. Run:
   ```powershell
   streamlit run app.py
   ```
8. Open the local URL shown in the terminal, usually `http://localhost:8501`.

## MySQL local connection
Choose MySQL in the sidebar and enter host `localhost`, port `3306`, username `root`, your MySQL password, and database `coffee_shop_lab9`.

## Deployment note
A cloud-hosted app cannot reach a MySQL server running only on your computer through `localhost`. For public deployment, use a hosted MySQL database and put its credentials in Streamlit Community Cloud > App settings > Secrets:

```toml
[mysql]
host = "YOUR_HOSTED_MYSQL_HOST"
port = 3306
user = "YOUR_DATABASE_USER"
password = "YOUR_DATABASE_PASSWORD"
database = "coffee_shop_lab9"
```

Push `app.py`, `requirements.txt`, and `README.md` to GitHub, then deploy the repository on Streamlit Community Cloud. Do not commit database passwords or secrets files. SQLite is suitable for local testing; hosted app files may be temporary, so use hosted MySQL for persistent deployed data.
