from database.database import connect_to_database, close_database

try:
    connect_to_database()
    print("MongoDB connection successful!")

except Exception as e:
    print("MongoDB connection failed:")
    print(repr(e))

finally:
    close_database()