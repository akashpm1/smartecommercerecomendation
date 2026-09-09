
from ai.llm import llm


def scoring_agent(
    user_preferences: dict,
    product_information: str,
    review_analysis: str
) -> str:

    prompt = f"""
You are a Product Scoring Agent.

Evaluate ONLY the products provided below.

USER REQUIREMENTS
Category: {user_preferences.get("category", "")}
Maximum Budget: {user_preferences.get("max_price", "")}
Requirements: {user_preferences.get("requirements", "")}
Usage: {user_preferences.get("usage", "")}

PRODUCT INFORMATION
{product_information}

CUSTOMER REVIEW ANALYSIS
{review_analysis}

SCORING CRITERIA

Requirement Match: 0-40
Budget Match: 0-25
Review Score: 0-20
Information Score: 0-15

Total Score = Requirement Score + Budget Score + Review Score + Information Score

IMPORTANT:

1. Score every product provided.
2. Do not invent products.
3. Do not invent prices.
4. Do not use outside knowledge.
5. Use the supplied product information and review analysis only.
6. A product within the user's maximum budget must not be described as above budget.
7. Return numeric scores only in the score fields.
8. Total Score must be the exact sum of the four scores.
9. The product name must appear exactly as provided.
10. Do NOT write "No valid products were found" if products are provided.

RETURN EXACTLY THIS FORMAT:

PRODUCT SCORES:

Product: <product name>
Requirement Score: <number>
Budget Score: <number>
Review Score: <number>
Information Score: <number>
Total Score: <number>

Product: <product name>
Requirement Score: <number>
Budget Score: <number>
Review Score: <number>
Information Score: <number>
Total Score: <number>

BEST PRODUCT:
<product name>

BEST SCORE:
<number>

REASON:
<short reason>

Do not add markdown tables.
Do not add extra score formats.
"""


    response = llm.invoke(prompt)

    return response.content
