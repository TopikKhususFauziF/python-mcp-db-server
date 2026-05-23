import json
import os
from pymongo import MongoClient


def get_customer_counts_by_city(mongo_uri: str = None) -> list:
    uri = mongo_uri or os.getenv("MDB_MCP_CONNECTION_STRING", "mongodb://localhost:27017/northwind")
    client = MongoClient(uri)
    db = client.get_default_database()

    pipeline = [
        {"$group": {"_id": "$city", "total_customers": {"$sum": 1}}},
        {"$sort": {"total_customers": -1}}
    ]
    result = list(db["customers"].aggregate(pipeline))
    client.close()
    return result


if __name__ == "__main__":
    counts = get_customer_counts_by_city()
    print(json.dumps(counts, indent=2, default=str))
