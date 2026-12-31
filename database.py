
import sqlite3

DATABASE_NAME = "wealthnest.db"


# 1. Create database and table
def create_database():

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fixed_deposits (
            fd_id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_name TEXT NOT NULL,
            bank_name TEXT NOT NULL,
            principal REAL NOT NULL,
            interest_rate REAL NOT NULL,
            start_date TEXT NOT NULL,
            maturity_date TEXT NOT NULL,
            compounding_frequency TEXT NOT NULL,
            UNIQUE(member_name, bank_name, principal, start_date)
        )
    """)

    connection.commit()
    connection.close()

    print("Database and table ready!")


# 2. Insert sample family data
def insert_sample_data():

    fd_records = [
        ("Father", "SBI", 500000, 7.1,
         "2025-01-01", "2028-01-01", "Quarterly"),

        ("Mother", "HDFC", 300000, 7.0,
         "2025-06-01", "2028-06-01", "Quarterly"),

        ("Daughter", "SBI", 100000, 6.8,
         "2025-03-01", "2027-03-01", "Quarterly")
    ]

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.executemany("""
        INSERT OR IGNORE INTO fixed_deposits (
            member_name,
            bank_name,
            principal,
            interest_rate,
            start_date,
            maturity_date,
            compounding_frequency
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, fd_records)

    connection.commit()
    connection.close()

    print("Sample data inserted!")


# 3. Retrieve FD details for a family member
def get_fd_details(member_name):

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM fixed_deposits
        WHERE member_name = ?
    """, (member_name,))

    records = cursor.fetchall()

    connection.close()

    return records


# 4. Main program
if __name__ == "__main__":

    create_database()

    insert_sample_data()

    records = get_fd_details("Father")

    print("\n--- Father's FD Details ---")

    for record in records:
        print(record)
