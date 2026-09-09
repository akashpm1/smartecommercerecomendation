from ai.llm import llm


def recommendation_agent(
    user_preferences: dict,
    product_information: str,
    review_analysis: str,
    scoring_result: str,
    ranking_result: str
) -> str:

    if product_information == "NO_PRODUCTS_FOUND":

        return """
No matching product was found.

The available products do not satisfy the user's
requirements and budget.

Please try increasing the budget or changing
the product requirements.
"""

    prompt = f"""
You are the Final Recommendation Agent in a
multi-agent e-commerce recommendation system.

Your job is to provide the final product recommendation.

IMPORTANT RULES:

1. Recommend ONLY products present in PRODUCT INFORMATION.
2. Do NOT invent products.
3. Do NOT invent prices.
4. Do NOT invent specifications.
5. Do NOT use outside knowledge.
6. Use the scoring and ranking results.
7. Respect the user's maximum budget.
8. Use customer reviews when explaining the recommendation.
9. If there is only one product, evaluate that product directly.

USER REQUIREMENTS:

Category:
{user_preferences.get("category", "")}

Maximum Budget:
₹{user_preferences.get("max_price", "")}

Requirements:
{user_preferences.get("requirements", "")}

Usage:
{user_preferences.get("usage", "")}


PRODUCT INFORMATION:

{product_information}


CUSTOMER REVIEW ANALYSIS:

{review_analysis}


PRODUCT SCORING:

{scoring_result}


PRODUCT RANKING:

{ranking_result}


Provide the final recommendation in exactly this format:

Recommended Product:
[product name]

Price:
[price]

Why this product:
- [reason 1]
- [reason 2]
- [reason 3]

Comparison:
[short comparison based ONLY on provided information]

Potential Concerns:
- [concern]

Final Recommendation:
[short conclusion]

IMPORTANT:
Use ONLY the information supplied in this prompt.
Do not invent any information.
"""

    response = llm.invoke(prompt)

    return response.content