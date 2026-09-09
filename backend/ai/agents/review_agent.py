from ai.llm import llm


def review_agent(reviews: list[str]) -> str:
    if not reviews:
        return "No reviews available for this product."

    reviews_text = "\n".join(
        f"- {review}"
        for review in reviews
    )

    prompt = f"""
You are a Review Analysis Agent for an e-commerce
recommendation system.

Analyze the following customer reviews.

Reviews:
{reviews_text}

Provide the following:

1. Overall sentiment
2. Positive aspects
3. Negative aspects
4. Common customer concerns
5. Short overall summary

Do not recommend products.
Only analyze the customer reviews.
"""

    response = llm.invoke(prompt)

    return response.content