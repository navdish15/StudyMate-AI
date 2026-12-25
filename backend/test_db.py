from db import get_db_connection

try:
    connection = get_db_connection()

    print("MySQL connection successful!")

    cursor = connection.cursor()
    cursor.execute("SELECT DATABASE()")

    result = cursor.fetchone()

    print("Connected database:", result["DATABASE()"])

    cursor.close()
    connection.close()

except Exception as error:
    print("Database connection failed:", error)