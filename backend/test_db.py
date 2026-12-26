try:
    from app.database import check_database_connection

    check_database_connection()

    print("MongoDB Connected Successfully!")

except Exception as e:
    print("Error Type:", type(e).__name__)
    print("MongoDB Error:", e)