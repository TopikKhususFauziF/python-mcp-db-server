import os
import json
from mcp.server.fastmcp import FastMCP
import mysql.connector
from pymongo import MongoClient
from bson import ObjectId

# Inisialisasi MCP Server
mcp = FastMCP("Python_Database_MCP")

# -----------------------------------------
# TOOLS UNTUK MYSQL
# -----------------------------------------
@mcp.tool()
def query_mysql(query: str) -> str:
    """
    Menjalankan query SQL (SELECT, INSERT, UPDATE, DELETE) pada database MySQL.
    """
    try:
        conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", 3306)),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASS", ""),
            database=os.getenv("MYSQL_DB", "northwind")
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query)
        
        # Jika query mengubah data (INSERT/UPDATE/DELETE), lakukan commit
        if query.strip().upper().startswith(("INSERT", "UPDATE", "DELETE")):
            conn.commit()
            return json.dumps({"status": "success", "rows_affected": cursor.rowcount})
        
        # Jika query adalah SELECT, kembalikan datanya
        result = cursor.fetchall()
        return json.dumps(result, indent=2, default=str)
        
    except Exception as e:
        return f"Error MySQL: {str(e)}"
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# -----------------------------------------
# TOOLS UNTUK MONGODB
# -----------------------------------------
@mcp.tool()
def find_mongodb_documents(collection_name: str, query_filter: str = "{}", limit: int = 50) -> str:
    """
    Mengambil dokumen dari MongoDB. query_filter harus berupa string JSON.
    """
    try:
        # Mengambil connection string dari environment variable
        conn_str = os.getenv("MDB_MCP_CONNECTION_STRING", "mongodb://172.29.88.203:27017/northwind")
        client = MongoClient(conn_str)
        
        # Mengambil nama database langsung dari URI
        db = client.get_default_database()
        collection = db[collection_name]

        # Parsing string filter menjadi dictionary Python
        filter_dict = json.loads(query_filter)
        
        cursor = collection.find(filter_dict).limit(limit)
        
        results = []
        for doc in cursor:
            # Konversi ObjectId ke string agar kompatibel dengan JSON
            if '_id' in doc and isinstance(doc['_id'], ObjectId):
                doc['_id'] = str(doc['_id'])
            results.append(doc)
            
        return json.dumps(results, indent=2)
        
    except Exception as e:
         return f"Error MongoDB: {str(e)}"
    finally:
        if 'client' in locals():
            client.close()

@mcp.tool()
def aggregate_customers_by_city() -> str:
    """Hitung total pelanggan per kota di collection customers."""
    try:
        conn_str = os.getenv("MDB_MCP_CONNECTION_STRING", "mongodb://localhost:27017/northwind")
        client = MongoClient(conn_str)
        db = client.get_default_database()

        pipeline = [
            {"$group": {"_id": "$city", "total_customers": {"$sum": 1}}},
            {"$sort": {"total_customers": -1}}
        ]

        cursor = db["customers"].aggregate(pipeline)
        results = []
        for doc in cursor:
            if '_id' in doc and isinstance(doc['_id'], ObjectId):
                doc['_id'] = str(doc['_id'])
            results.append(doc)
        return json.dumps(results, indent=2, default=str)
    except Exception as e:
        return f"Error MongoDB: {str(e)}"
    finally:
        if 'client' in locals():
            client.close()


@mcp.tool()
def insert_mongodb_customer(customer_data: str) -> str:
    """Insert a new customer document into customers collection."""
    try:
        conn_str = os.getenv("MDB_MCP_CONNECTION_STRING", "mongodb://localhost:27017/northwind")
        client = MongoClient(conn_str)
        db = client.get_default_database()
        document = json.loads(customer_data)
        result = db["customers"].insert_one(document)
        return json.dumps({"inserted_id": str(result.inserted_id)})
    except Exception as e:
        return f"Error MongoDB: {str(e)}"
    finally:
        if 'client' in locals():
            client.close()


@mcp.tool()
def update_mongodb_customer(filter_json: str, update_json: str) -> str:
    """Update one customer document in customers collection."""
    try:
        conn_str = os.getenv("MDB_MCP_CONNECTION_STRING", "mongodb://localhost:27017/northwind")
        client = MongoClient(conn_str)
        db = client.get_default_database()
        filter_dict = json.loads(filter_json)
        update_dict = json.loads(update_json)
        if not update_dict:
            return "Error MongoDB: update data cannot be empty"
        result = db["customers"].update_one(filter_dict, {"$set": update_dict})
        return json.dumps({"matched_count": result.matched_count, "modified_count": result.modified_count})
    except Exception as e:
        return f"Error MongoDB: {str(e)}"
    finally:
        if 'client' in locals():
            client.close()


@mcp.tool()
def delete_mongodb_customer(filter_json: str) -> str:
    """Delete one customer document from customers collection."""
    try:
        conn_str = os.getenv("MDB_MCP_CONNECTION_STRING", "mongodb://localhost:27017/northwind")
        client = MongoClient(conn_str)
        db = client.get_default_database()
        filter_dict = json.loads(filter_json)
        result = db["customers"].delete_one(filter_dict)
        return json.dumps({"deleted_count": result.deleted_count})
    except Exception as e:
        return f"Error MongoDB: {str(e)}"
    finally:
        if 'client' in locals():
            client.close()


@mcp.tool()
def compare_customers_mongodb_mysql() -> str:
    """Compare customer names between MongoDB customers collection and MySQL customers table."""
    try:
        mongo_conn = os.getenv("MDB_MCP_CONNECTION_STRING", "mongodb://localhost:27017/northwind")
        mongo_client = MongoClient(mongo_conn)
        mongo_db = mongo_client.get_default_database()
        mongo_customers = list(mongo_db["customers"].find({}, {"name": 1, "email": 1}))
        mongo_names = {c.get("name") or c.get("email") for c in mongo_customers if c.get("name") or c.get("email")}

        mysql_conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", 3306)),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASS", ""),
            database=os.getenv("MYSQL_DB", "northwind")
        )
        cursor = mysql_conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers LIMIT 100")
        mysql_customers = cursor.fetchall()
        cursor.close()
        mysql_names = {row.get("contact_name") or row.get("name") or row.get("email") for row in mysql_customers if row.get("contact_name") or row.get("name") or row.get("email")}
        mysql_conn.close()

        only_in_mongo = sorted(list(mongo_names - mysql_names))
        only_in_mysql = sorted(list(mysql_names - mongo_names))
        return json.dumps({"only_in_mongo": only_in_mongo, "only_in_mysql": only_in_mysql, "mongo_count": len(mongo_names), "mysql_count": len(mysql_names)}, indent=2, default=str)
    except Exception as e:
        return f"Error compare customers: {str(e)}"
    finally:
        if 'mongo_client' in locals():
            mongo_client.close()

# Jalankan server
if __name__ == "__main__":
    mcp.run()