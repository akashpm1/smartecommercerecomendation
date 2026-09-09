from database import client, mongo_db


try:
    result = client.admin.command("ping")
    print("MongoDB connection successful!")
    print({"database": mongo_db.name, "ping": result["ok"]})

except Exception as e:
    print("MongoDB connection failed!")
    print(e)