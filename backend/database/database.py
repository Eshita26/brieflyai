import os
from datetime import datetime, timezone

from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME", "brieflyai")

# Database variables
client = None
db = None
briefs_collection = None


# -----------------------------------
# CONNECT TO MONGODB
# -----------------------------------

def connect_to_database():

    global client, db, briefs_collection

    if not MONGODB_URI:
        raise RuntimeError(
            "MONGODB_URI is missing in .env file"
        )

    client = MongoClient(
        MONGODB_URI,
        serverSelectionTimeoutMS=10000
    )

    client.admin.command("ping")

    db = client[DATABASE_NAME]

    briefs_collection = db["briefs"]

    print("MongoDB connected successfully!")

    return briefs_collection


# -----------------------------------
# GET COLLECTION
# -----------------------------------

def get_briefs_collection():

    global briefs_collection

    if briefs_collection is None:
        connect_to_database()

    return briefs_collection


# -----------------------------------
# SAVE PROJECT BRIEF
# -----------------------------------

def save_brief(brief_id: str, brief_data: dict):

    collection = get_briefs_collection()

    document = {
        "_id": brief_id,
        **brief_data,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    collection.insert_one(document)

    return brief_id


# -----------------------------------
# RETRIEVE PROJECT BRIEF
# -----------------------------------

def get_brief(brief_id: str):

    collection = get_briefs_collection()

    document = collection.find_one({
        "_id": brief_id
    })

    return document


# -----------------------------------
# GET ALL PROJECT BRIEFS
# -----------------------------------

def get_all_briefs():

    collection = get_briefs_collection()

    briefs = collection.find(
        {},
        {
            "_id": 1,
            "domain": 1,
            "objective": 1,
            "created_at": 1
        }
    ).sort("created_at", -1)

    result = []

    for brief in briefs:

        result.append({
            "brief_id": brief["_id"],
            "domain": brief.get("domain", "Unknown"),
            "objective": brief.get("objective", ""),
            "created_at": brief.get("created_at")
        })

    return result


# -----------------------------------
# UPDATE PROJECT BRIEF
# -----------------------------------

def update_brief(brief_id: str, updated_data: dict):

    collection = get_briefs_collection()

    result = collection.update_one(
        {"_id": brief_id},
        {"$set": updated_data}
    )

    return result.matched_count > 0


# -----------------------------------
# DELETE PROJECT BRIEF
# -----------------------------------

def delete_brief(brief_id: str):

    collection = get_briefs_collection()

    result = collection.delete_one({
        "_id": brief_id
    })

    return result.deleted_count > 0


# -----------------------------------
# CLOSE DATABASE CONNECTION
# -----------------------------------

def close_database():

    global client, db, briefs_collection

    if client is not None:
        client.close()

    client = None
    db = None
    briefs_collection = None