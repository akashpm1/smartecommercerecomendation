from database import SessionLocal
from ai.agents.product_agent import product_agent


db = SessionLocal()

try:
    products = product_agent(
        db=db,
        category="Smartphone",
        max_price=80000
    )

    print("\n===== PRODUCT AGENT RESULT =====\n")

    if not products:
        print("No matching products found.")

    for product in products:
        print(f"ID: {product.id}")
        print(f"Name: {product.name}")
        print(f"Category: {product.category}")
        print(f"Price: ₹{product.price}")
        print(f"Description: {product.description}")
        print("-" * 40)

finally:
    db.close()