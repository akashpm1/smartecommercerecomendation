from ai.workflow.graph import recommendation_graph


user_query = """
I need a smartphone under ₹80,000.
I want a good camera, good battery life,
and good performance.
"""


initial_state = {
    "user_query": user_query,
    "user_preferences": "",
    "products": [],
    "review_analysis": "",
    "final_recommendation": ""
}


print("===== STARTING MULTI-AGENT WORKFLOW =====\n")


result = recommendation_graph.invoke(initial_state)


print("\n===== FINAL RECOMMENDATION =====\n")

print(result["final_recommendation"])

print("\n===== WORKFLOW COMPLETED =====")