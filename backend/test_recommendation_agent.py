from ai.agents.recommendation_agent import recommendation_agent


user_preferences = """
I need a smartphone under ₹80,000.
I want a good camera, good battery life,
and good performance.
"""


product_information = """
Name: Samsung Galaxy S25
Category: Smartphone
Price: ₹79,999
Description: 5G Android smartphone with powerful performance.
"""


review_analysis = """
Overall Sentiment: Generally positive.

Positive aspects:
- Excellent camera quality
- Good battery life
- Very good performance

Negative aspects:
- Phone gets warm while gaming
- Slightly expensive

Common concerns:
- Heating during gaming
- Price
"""


print("CALLING RECOMMENDATION AGENT...")

result = recommendation_agent(
    user_preferences=user_preferences,
    product_information=product_information,
    review_analysis=review_analysis
)

print("\n===== RECOMMENDATION RESULT =====\n")
print(result)

print("\nTEST FINISHED")