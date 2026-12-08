import sqlite3
import os


DB_FOLDER = "database"

DB_PATH = os.path.join(
    DB_FOLDER,
    "electricity.db"
)


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def connect_db():

    os.makedirs(
        DB_FOLDER,
        exist_ok=True
    )

    return sqlite3.connect(DB_PATH)


# --------------------------------------------------
# CREATE TABLES
# --------------------------------------------------

def create_tables():

    conn = connect_db()
    cursor = conn.cursor()


    # --------------------------------------------------
    # USERS
    # --------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)


    # --------------------------------------------------
    # APPLIANCES
    # --------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appliances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            power_watt REAL NOT NULL,
            hours_per_day REAL NOT NULL,
            quantity INTEGER DEFAULT 1,

            FOREIGN KEY(user_id)
            REFERENCES users(id)
        )
    """)


    # --------------------------------------------------
    # USAGE HISTORY
    # --------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usage_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            appliance_id INTEGER,

            date TEXT NOT NULL,

            units REAL NOT NULL,

            FOREIGN KEY(user_id)
            REFERENCES users(id),

            FOREIGN KEY(appliance_id)
            REFERENCES appliances(id)
        )
    """)


    conn.commit()
    conn.close()


# --------------------------------------------------
# TEST
# --------------------------------------------------

if __name__ == "__main__":

    create_tables()

    print(
        "Database and tables created successfully!"
    )