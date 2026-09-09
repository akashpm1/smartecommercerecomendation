print("TEST FILE STARTED")

from ai.agents.review_agent import review_agent

print("REVIEW AGENT IMPORTED")

reviews = [
    "Excellent phone with a great camera and battery life."
]

print("CALLING REVIEW AGENT...")

result = review_agent(reviews)

print("\n===== REVIEW AGENT RESULT =====\n")
print(result)

print("\nTEST FINISHED")