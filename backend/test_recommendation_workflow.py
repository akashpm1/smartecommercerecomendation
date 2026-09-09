
from ai.workflow.graph import recommendation_graph


print("===== RECOMMENDATION WORKFLOW TEST =====")

initial_state = {
    "user_query":
        "I need a good smartphone with excellent camera and battery life under 50000",

    "user_preferences": {},

    "products": [],

    "review_analysis": "",

    "scoring_result": "",

    "ranking_result": "",

    "final_recommendation": ""
}


print("\nStarting workflow...\n")


result = recommendation_graph.invoke(
    initial_state
)


print("===== USER PREFERENCES =====")
print(
    result["user_preferences"]
)


print("\n===== PRODUCTS =====")

for product in result["products"]:

    print(
        f"{product.name} | "
        f"{product.category} | "
        f"₹{product.price}"
    )


print("\n===== REVIEW ANALYSIS =====")

print(
    result["review_analysis"]
)


print("\n===== PRODUCT SCORING =====")

print(
    result["scoring_result"]
)


print("\n===== PRODUCT RANKING =====")

print(
    result["ranking_result"]
)


print("\n===== FINAL RECOMMENDATION =====")

print(
    result["final_recommendation"]
)


print("\n===== TEST COMPLETED =====")
