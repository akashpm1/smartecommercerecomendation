from typing import TypedDict

from ai.llm import llm


class UserPreferences(TypedDict):
    category: str
    max_price: float
    requirements: str
    usage: str


structured_llm = llm.with_structured_output(UserPreferences)


def user_agent(user_query: str) -> UserPreferences:

    prompt = f"""
You are a User Preference Analysis Agent for an e-commerce
recommendation system.

Analyze the following user request:

{user_query}

Extract:

- category: the requested product category
- max_price: maximum budget as a number
- requirements: important product requirements
- usage: intended usage

If no maximum budget is mentioned, use 1000000.

Do not recommend a product.
Only extract the user's requirements.
"""

    response = structured_llm.invoke(prompt)

    return response