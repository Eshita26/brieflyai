from database.database import (
    connect_to_database,
    save_brief,
    get_brief,
    close_database
)

try:
    connect_to_database()

    sample_brief = {
        "domain": "E-Commerce",
        "objective": "Build an online bakery store",
        "target_users": ["customers", "bakery owner"],
        "requirements": [],
        "questions": [],
        "assumptions": [],
        "risks": []
    }

    # Save brief
    save_brief("test123", sample_brief)

    print("\nBrief saved successfully!")

    # Retrieve brief
    result = get_brief("test123")

    print("\nRetrieved brief:")
    print(result)

    if result:
        print("\nDATABASE CRUD TEST PASSED!")

except Exception as e:
    print("Database error:", e)

finally:
    close_database()