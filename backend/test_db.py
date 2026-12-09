from database import get_db_connection

try:
    conn = get_db_connection()
    print("MySQL Database Connected Successfully!")
    conn.close()
except Exception as e:
    print("Database Connection Failed:", e)