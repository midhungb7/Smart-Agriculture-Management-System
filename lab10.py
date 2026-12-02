
import streamlit as st
import sqlite3
import mysql.connector

st.title("🌱 Smart Agriculture Management")

# 1. DATABASE CONNECTION

db = st.sidebar.selectbox("Select Database", ["SQLite", "MySQL"])

def connect():
    if db == "SQLite":
        return sqlite3.connect("agriculture.db")
    else:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="root@123",
            database="agriculture"
        )

# 2. CREATE TABLE

def create_table():
    con = connect()
    cur = con.cursor()

    if db == "SQLite":
        cur.execute("""
        CREATE TABLE IF NOT EXISTS farm(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT,
            crop TEXT,
            area REAL,
            rainfall REAL,
            yield_value REAL,
            price REAL,
            season TEXT
        )
        """)
    else:
        cur.execute("""
        CREATE TABLE IF NOT EXISTS farm(
            id INT AUTO_INCREMENT PRIMARY KEY,
            location VARCHAR(100),
            crop VARCHAR(50),
            area FLOAT,
            rainfall FLOAT,
            yield_value FLOAT,
            price FLOAT,
            season VARCHAR(30)
        )
        """)

    con.commit()
    cur.close()
    con.close()

# 3. INSERT RECORD

def insert_record(data):
    con = connect()
    cur = con.cursor()

    try:
        mark = "?" if db == "SQLite" else "%s"

        sql = f"""INSERT INTO farm
        (location, crop, area, rainfall, yield_value, price, season)
        VALUES ({mark}, {mark}, {mark}, {mark}, {mark}, {mark}, {mark})"""

        cur.execute(sql, data)
        con.commit()
        st.success("Record added!")

    except Exception as e:
        con.rollback()
        st.error(str(e))

    finally:
        cur.close()
        con.close()

# 4. READ RECORDS

def read_records():
    con = connect()
    cur = con.cursor()

    cur.execute("SELECT * FROM farm")
    records = cur.fetchall()

    cur.close()
    con.close()
    return records

# 5. SEARCH RECORD

def search_record(crop):
    con = connect()
    cur = con.cursor()

    mark = "?" if db == "SQLite" else "%s"

    cur.execute(
        f"SELECT * FROM farm WHERE crop LIKE {mark}",
        ("%" + crop + "%",)
    )

    records = cur.fetchall()
    cur.close()
    con.close()
    return records

# 6. UPDATE RECORD

def update_record(record_id, price):
    con = connect()
    cur = con.cursor()

    try:
        mark = "?" if db == "SQLite" else "%s"

        cur.execute(
            f"UPDATE farm SET price={mark} WHERE id={mark}",
            (price, record_id)
        )

        con.commit()

        if cur.rowcount > 0:
            st.success("Price updated!")
        else:
            st.warning("Record not found.")

    except Exception as e:
        con.rollback()
        st.error(str(e))

    finally:
        cur.close()
        con.close()

# 7. DELETE RECORD

def delete_record(record_id):
    con = connect()
    cur = con.cursor()

    try:
        mark = "?" if db == "SQLite" else "%s"

        cur.execute(
            f"DELETE FROM farm WHERE id={mark}",
            (record_id,)
        )

        con.commit()

        if cur.rowcount > 0:
            st.success("Record deleted!")
        else:
            st.warning("Record not found.")

    except Exception as e:
        con.rollback()
        st.error(str(e))

    finally:
        cur.close()
        con.close()

# 8. CREATE TABLE

try:
    create_table()
    st.sidebar.success("Database Connected")
except Exception as e:
    st.error(str(e))
    st.stop()

# 9. NAVIGATION

menu = st.sidebar.radio(
    "Navigation",
    ["Add Farm", "View Records", "Update", "Delete"]
)

# ADD FARM

if menu == "Add Farm":

    st.subheader("Add New Farm")

    location = st.text_input("Farm Location")
    crop = st.selectbox("Crop", ["Rice", "Wheat", "Maize", "Ragi"])
    area = st.number_input("Area (Hectares)", min_value=0.0)
    rainfall = st.number_input("Rainfall (mm)", min_value=0.0)
    yield_value = st.number_input("Yield (Tonnes)", min_value=0.0)
    price = st.number_input("Market Price", min_value=0.0)
    season = st.selectbox("Season", ["Kharif", "Rabi", "Zaid"])

    if st.button("Add Record"):

        if location.strip() == "":
            st.warning("Enter location")
        else:
            data = (location, crop, area, rainfall,
                    yield_value, price, season)
            insert_record(data)

# VIEW FARM RECORDS

elif menu == "View Records":

    st.subheader("Farm Records")

    crop = st.text_input("Search Crop")

    if crop:
        records = search_record(crop)
    else:
        records = read_records()

    columns = ["ID", "Location", "Crop", "Area",
               "Rainfall", "Yield", "Price", "Season"]

    if records:
        st.dataframe(
            [dict(zip(columns, r)) for r in records]
        )
    else:
        st.info("No records found.")

    st.subheader("Farm Condition")

    for r in records:
        if r[4] >= 500:
            st.success(r[2] + " - Good rainfall")
        else:
            st.warning(r[2] + " - Low rainfall")

# UPDATE FARM

elif menu == "Update":

    st.subheader("Update Crop Price")

    record_id = st.number_input("Enter Farm ID", min_value=1)
    price = st.number_input("New Price", min_value=0.0)

    if st.button("Update"):
        update_record(record_id, price)

# DELETE FARM

elif menu == "Delete":

    st.subheader("Delete Farm Record")

    record_id = st.number_input("Enter Farm ID", min_value=1)

    if st.button("Delete"):
        delete_record(record_id)
