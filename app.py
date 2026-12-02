import sqlite3
import streamlit as st

st.set_page_config(page_title="Coffee Shop Management", page_icon="☕", layout="wide")
DB_NAME = "coffee_shop_lab9"
SQLITE_FILE = "coffee_shop_lab9.db"

# ---------------- DATABASE CONNECTION ----------------
def mysql_settings():
    try:
        cfg = st.secrets["mysql"]
        return {"host": cfg["host"], "port": int(cfg.get("port", 3306)),
                "user": cfg["user"], "password": cfg["password"],
                "database": cfg.get("database", DB_NAME)}
    except Exception:
        cfg = st.session_state
        if not cfg.get("mysql_password"):
            raise ValueError("Enter your MySQL password in the sidebar.")
        return {"host": cfg.get("mysql_host", "localhost"),
                "port": int(cfg.get("mysql_port", 3306)),
                "user": cfg.get("mysql_user", "root"),
                "password": cfg["mysql_password"],
                "database": cfg.get("mysql_database", DB_NAME)}


def get_connection(db):
    if db == "SQLite":
        return sqlite3.connect(SQLITE_FILE)
    import mysql.connector
    return mysql.connector.connect(**mysql_settings())


def ph(db):
    return "?" if db == "SQLite" else "%s"


def create_table(db):
    conn = get_connection(db)
    cur = conn.cursor()
    try:
        if db == "SQLite":
            sql = """CREATE TABLE IF NOT EXISTS coffee_orders (
                order_id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL,
                coffee_name TEXT NOT NULL, quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL, category TEXT NOT NULL)"""
        else:
            sql = """CREATE TABLE IF NOT EXISTS coffee_orders (
                order_id INT PRIMARY KEY, customer_name VARCHAR(100) NOT NULL,
                coffee_name VARCHAR(100) NOT NULL, quantity INT NOT NULL,
                unit_price DECIMAL(10,2) NOT NULL, category VARCHAR(50) NOT NULL)"""
        cur.execute(sql)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

# ---------------- CRUD FUNCTIONS ----------------
def insert_order(db, order_id, customer, coffee, quantity, price, category):
    conn = get_connection(db)
    cur = conn.cursor()
    p = ph(db)
    try:
        cur.execute(f"INSERT INTO coffee_orders VALUES ({p},{p},{p},{p},{p},{p})",
                    (order_id, customer, coffee, quantity, price, category))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def read_orders(db, search="", category="All"):
    conn = get_connection(db)
    cur = conn.cursor()
    p = ph(db)
    sql = "SELECT order_id, customer_name, coffee_name, quantity, unit_price, category FROM coffee_orders WHERE 1=1"
    params = []
    if category != "All":
        sql += f" AND category={p}"
        params.append(category)
    if search.strip():
        cast_type = "CHAR" if db == "MySQL" else "TEXT"
        sql += f" AND (CAST(order_id AS {cast_type}) LIKE {p} OR customer_name LIKE {p} OR coffee_name LIKE {p})"
        term = f"%{search.strip()}%"
        params.extend([term, term, term])
    sql += " ORDER BY order_id"
    try:
        cur.execute(sql, tuple(params))
        rows = cur.fetchall()
        names = [col[0] for col in cur.description]
        return [dict(zip(names, row)) for row in rows]
    finally:
        cur.close()
        conn.close()


def update_order(db, order_id, customer, coffee, quantity, price, category):
    conn = get_connection(db)
    cur = conn.cursor()
    p = ph(db)
    try:
        cur.execute(f"""UPDATE coffee_orders SET customer_name={p}, coffee_name={p},
                    quantity={p}, unit_price={p}, category={p} WHERE order_id={p}""",
                    (customer, coffee, quantity, price, category, order_id))
        changed = cur.rowcount
        conn.commit()
        return changed
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def delete_order(db, order_id):
    conn = get_connection(db)
    cur = conn.cursor()
    p = ph(db)
    try:
        cur.execute(f"DELETE FROM coffee_orders WHERE order_id={p}", (order_id,))
        deleted = cur.rowcount
        conn.commit()
        return deleted
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

# ---------------- STREAMLIT INTERFACE ----------------
st.title("☕ Coffee Shop Management System")
st.caption("Lab 10 | Streamlit + Python DB-API | SQLite and MySQL")
st.write("Manage coffee orders using the Create, Read, Update and Delete options.")

with st.sidebar:
    st.header("Database Selection")
    db = st.radio("Choose database", ["SQLite", "MySQL"])
    if db == "SQLite":
        st.caption(f"Database file: {SQLITE_FILE}")
    else:
        st.text_input("MySQL host", "localhost", key="mysql_host")
        st.number_input("MySQL port", 1, 65535, 3306, key="mysql_port")
        st.text_input("MySQL username", "root", key="mysql_user")
        st.text_input("MySQL password", type="password", key="mysql_password")
        st.text_input("Database name", DB_NAME, key="mysql_database")
    page = st.radio("Navigation", ["Create", "Read", "Update", "Delete"])

try:
    create_table(db)
    st.sidebar.success(f"{db} connected")
except Exception as e:
    st.sidebar.error("Connection failed")
    st.error(f"Could not connect to {db}: {e}")
    st.info("Check that MySQL Server is running and your credentials are correct. For SQLite, keep coffee_shop_lab9.db beside app.py.")
    st.stop()

try:
    existing = read_orders(db)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Orders", len(existing))
    c2.metric("Total Items", sum(int(x["quantity"]) for x in existing))
    c3.metric("Order Value", f"₹{sum(float(x['quantity']) * float(x['unit_price']) for x in existing):,.2f}")
except Exception as e:
    st.warning(f"Summary could not be loaded: {e}")

if page == "Create":
    st.subheader("Create – Add New Order")
    with st.form("create_form", clear_on_submit=True):
        a, b = st.columns(2)
        order_id = a.number_input("Order ID", min_value=1, step=1)
        customer = a.text_input("Customer Name")
        coffee = a.text_input("Coffee Name")
        quantity = b.number_input("Quantity", min_value=1, step=1, value=1)
        price = b.number_input("Unit Price (₹)", min_value=0.01, value=100.0, step=10.0)
        category = b.selectbox("Category", ["Hot", "Cold"])
        submitted = st.form_submit_button("Insert Record", type="primary")
    if submitted:
        if not customer.strip() or not coffee.strip():
            st.error("Enter customer name and coffee name.")
        else:
            try:
                insert_order(db, int(order_id), customer.strip(), coffee.strip(), int(quantity), float(price), category)
                st.success("Record inserted successfully.")
                st.rerun()
            except Exception as e:
                st.error(f"Insert failed: {e}")

elif page == "Read":
    st.subheader("Read – View and Search Orders")
    a, b = st.columns([2, 1])
    search = a.text_input("Search by order ID, customer or coffee")
    category = b.selectbox("Filter category", ["All", "Hot", "Cold"])
    try:
        rows = read_orders(db, search, category)
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)
            st.success(f"{len(rows)} record(s) found.")
        else:
            st.info("No records found.")
    except Exception as e:
        st.error(f"Read failed: {e}")

elif page == "Update":
    st.subheader("Update – Edit an Existing Order")
    try:
        rows = read_orders(db)
        if not rows:
            st.info("No records available to update.")
        else:
            by_id = {r["order_id"]: r for r in rows}
            selected_id = st.selectbox("Select Order ID", list(by_id))
            old = by_id[selected_id]
            with st.form("update_form"):
                a, b = st.columns(2)
                customer = a.text_input("Customer Name", str(old["customer_name"]))
                coffee = a.text_input("Coffee Name", str(old["coffee_name"]))
                quantity = a.number_input("Quantity", min_value=1, step=1, value=int(old["quantity"]))
                price = b.number_input("Unit Price (₹)", min_value=0.01, value=float(old["unit_price"]), step=10.0)
                cats = ["Hot", "Cold"]
                current = str(old["category"])
                category = b.selectbox("Category", cats, index=cats.index(current) if current in cats else 0)
                submitted = st.form_submit_button("Update Record", type="primary")
            if submitted:
                if not customer.strip() or not coffee.strip():
                    st.error("Customer and coffee names cannot be empty.")
                else:
                    update_order(db, int(selected_id), customer.strip(), coffee.strip(), int(quantity), float(price), category)
                    st.success(f"Order {selected_id} updated.")
                    st.rerun()
    except Exception as e:
        st.error(f"Update failed: {e}")

elif page == "Delete":
    st.subheader("Delete – Remove an Order")
    try:
        rows = read_orders(db)
        if not rows:
            st.info("No records available to delete.")
        else:
            by_id = {r["order_id"]: r for r in rows}
            selected_id = st.selectbox("Select Order ID", list(by_id))
            chosen = by_id[selected_id]
            st.warning(f"Delete {chosen['coffee_name']} for {chosen['customer_name']} (Order ID {selected_id})?")
            confirm = st.checkbox("I confirm that I want to delete this order.")
            if st.button("Delete Record", type="primary", disabled=not confirm):
                if delete_order(db, int(selected_id)):
                    st.success("Record deleted successfully.")
                    st.rerun()
                else:
                    st.warning("Record was not found.")
    except Exception as e:
        st.error(f"Delete failed: {e}")

st.divider()
st.caption("Lab 10 – Coffee Shop Management | Python DB-API")
