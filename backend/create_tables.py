from database import client


client.admin.command("ping")
print("MongoDB connection verified successfully!")