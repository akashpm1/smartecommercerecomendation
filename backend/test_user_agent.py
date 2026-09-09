from ai.agents.user_agent import user_agent


query = """
I need a laptop under 70000 rupees for programming.
It should have at least 16GB RAM and good battery life.
"""


result = user_agent(query)

print("\n===== USER AGENT RESULT =====\n")
print(result)