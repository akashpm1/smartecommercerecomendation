
import re
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from ai.agents.user_agent import user_agent
from ai.agents.product_agent import product_agent
from ai.agents.review_agent import review_agent
from ai.agents.scoring_agent import scoring_agent
from ai.agents.ranking_agent import ranking_agent
from ai.agents.recommendation_agent import recommendation_agent

from database import SessionLocal


# ============================================================
# WORKFLOW STATE
# ============================================================

class RecommendationState(TypedDict):
    user_query: str
    user_preferences: dict
    products: list
    review_analysis: str
    scoring_result: str
    ranking_result: str
    final_recommendation: str


# ============================================================
# USER AGENT
# ============================================================

def user_node(state: RecommendationState):

    query = state["user_query"].strip()
    query_lower = query.lower()
    between_match = re.search(
        r"between\s*[₹$]?\s*([\d,]+)\s*(?:and|to|-)\s*[₹$]?\s*([\d,]+)",
        query_lower
    )
    budget_match = re.search(
        r"(?:under|below|less than|within|budget(?: of)?)\D{0,10}(\d[\d,]*)",
        query_lower
    )
    minimum_price_match = re.search(
        r"(?:above|over|more than|greater than|at least)\D{0,10}(\d[\d,]*)",
        query_lower
    )
    category_aliases = {
        "smartphones": "smartphone",
        "smartphone": "smartphone",
        "redmi": "smartphone",
        "mobile": "smartphone",
        "phone": "smartphone",
        "iphone": "smartphone",
        "apple": "smartphone",
        "samsung": "smartphone",
        "motorola": "smartphone",
        "nokia": "smartphone",
        "lava": "smartphone",
        "reliance": "smartphone",
        "jio": "smartphone",
        "infinix": "smartphone",
        "infinx": "smartphone",
        "laptops": "laptop",
        "laptop": "laptop",
        "tablet": "tablet",
        "headphones": "headphone",
        "headphone": "headphone",
        "earbuds": "headphone",
        "earphones": "headphone",
        "boat": "headphone",
        "jbl": "headphone",
        "bose": "headphone",
        "sennheiser": "headphone",
        "skullcandy": "headphone",
        "noise": "headphone",
        "lg": "tv",
        "sony": "tv",
        "tcl": "tv",
        "oneplus": "tv",
        "xiaomi": "tv",
        "mi": "tv",
        "vu": "tv",
        "hisense": "tv",
        "televisions": "tv",
        "television": "tv",
        "tv": "tv",
        "cameras": "camera",
        "camera": "camera",
        "watch": "watch",
        "monitor": "monitor",
        "home appliances": "home-appliance",
        "home appliance": "home-appliance",
        "washing machines": "home-appliance",
        "washing machine": "home-appliance",
    }
    explicit_category_aliases = {
        "smartphones": "smartphone",
        "smartphone": "smartphone",
        "phones": "smartphone",
        "phone": "smartphone",
        "mobiles": "smartphone",
        "mobile": "smartphone",
        "laptops": "laptop",
        "laptop": "laptop",
        "headphones": "headphone",
        "headphone": "headphone",
        "earbuds": "headphone",
        "earphones": "headphone",
        "televisions": "tv",
        "television": "tv",
        "tvs": "tv",
        "tv": "tv",
        "cameras": "camera",
        "camera": "camera",
        "home appliances": "home-appliance",
        "home appliance": "home-appliance",
        "washing machines": "home-appliance",
        "washing machine": "home-appliance",
    }
    explicit_category = next(
        (
            mapped_category
            for term, mapped_category in explicit_category_aliases.items()
            if re.search(rf"\b{re.escape(term)}\b", query_lower)
        ),
        ""
    )
    category = explicit_category or next(
        (
            mapped_category
            for term, mapped_category in category_aliases.items()
            if re.search(rf"\b{re.escape(term)}\b", query_lower)
        ),
        ""
    )

    result = {
        "category": category,
        "min_price": (
            float(between_match.group(1).replace(",", ""))
            if between_match
            else float(minimum_price_match.group(1).replace(",", ""))
            if minimum_price_match
            else 0
        ),
        "max_price": (
            float(between_match.group(2).replace(",", ""))
            if between_match
            else float(budget_match.group(1).replace(",", "")) if budget_match else 1000000
        ),
        "requirements": query,
        "usage": "no usage specified"
    }

    if re.search(r"\bwashing machines?\b", query_lower):
        result["product_type"] = "washing machine"

    if not category:
        result["unsupported_query"] = True

    return {
        "user_preferences": result
    }


# ============================================================
# PRODUCT AGENT
# ============================================================

def product_node(state: RecommendationState):

    if state["user_preferences"].get("unsupported_query"):
        return {
            "products": []
        }

    db = SessionLocal()

    try:

        preferences = state["user_preferences"]

        category = preferences.get(
            "category",
            ""
        )

        max_price = float(
            preferences.get(
                "max_price",
                1000000
            )
        )
        min_price = float(preferences.get("min_price", 0))
        product_type = preferences.get("product_type", "")

        products = product_agent(
            db=db,
            category=category,
            max_price=max_price,
            min_price=min_price,
            product_type=product_type
        )

        query_lower = state["user_query"].lower()
        brand_aliases = {
            "iphone": "apple",
            "macbook": "apple",
            "redmi": "redmi",
            "samsung": "samsung",
            "apple": "apple",
            "oneplus": "oneplus",
            "vivo": "vivo",
            "oppo": "oppo",
            "realme": "realme",
            "poco": "poco",
            "motorola": "motorola",
            "nothing": "nothing",
            "google": "google",
            "pixel": "google",
            "iqoo": "iqoo",
            "motorola": "motorola",
            "nokia": "nokia",
            "lava": "lava",
            "reliance": "reliance",
            "jio": "reliance",
            "infinix": "infinix",
            "infinx": "infinix",
                "boat": "boat",
                "jbl": "jbl",
                "bose": "bose",
                "sennheiser": "sennheiser",
                "skullcandy": "skullcandy",
                "noise": "noise",
                "lg": "lg",
                "sony": "sony",
                "tcl": "tcl",
                "oneplus": "oneplus",
                "xiaomi": "xiaomi",
                "mi": "xiaomi",
                "vu": "vu",
                "hisense": "hisense",
                "canon": "canon",
                "nikon": "nikon",
                "fujifilm": "fujifilm",
                "fuji": "fujifilm",
                "gopro": "gopro",
                "panasonic": "panasonic",
                "olympus": "olympus",
                "kodak": "kodak",
        }
        requested_brands = {
            mapped_brand
            for brand, mapped_brand in brand_aliases.items()
            if re.search(rf"\b{re.escape(brand)}\b", query_lower)
        }
        if requested_brands:
            products = [
                product for product in products
                if any(
                    re.search(
                        rf"\b{re.escape(brand)}\b",
                        product.name.lower()
                    ) or (
                        brand == "reliance"
                        and re.search(r"\bjio\b", product.name.lower())
                    )
                    for brand in requested_brands
                )
            ]

        min_price = float(preferences.get("min_price", 0))
        if min_price:
            products = [product for product in products if product.price >= min_price]

        return {
            "products": products
        }

    finally:

        db.close()


# ============================================================
# REVIEW AGENT
# ============================================================

def review_node(state: RecommendationState):

    products = state["products"]

    if not products:

        return {
            "review_analysis":
                "No products available for review analysis."
        }

    db = SessionLocal()

    try:

        from models.review import Review

        all_analysis = []

        for product in products:

            reviews = db.find_reviews(product.id)

            review_texts = [
                f"Rating: {review.rating}/5 - "
                f"{review.comment}"
                for review in reviews
            ]

            if not review_texts:

                analysis = (
                    "No customer reviews available."
                )

            else:
                average_rating = sum(review.rating for review in reviews) / len(reviews)
                analysis = (
                    f"Average rating: {average_rating:.1f}/5. "
                    f"{len(reviews)} customer review(s) available."
                )

            product_analysis = f"""
PRODUCT:
{product.name}

CATEGORY:
{product.category}

PRICE:
₹{product.price}

DESCRIPTION:
{product.description}

REVIEW ANALYSIS:
{analysis}
"""

            all_analysis.append(
                product_analysis
            )

        return {
            "review_analysis":
                "\n\n".join(all_analysis)
        }

    finally:

        db.close()


# ============================================================
# SCORING AGENT
# ============================================================

def scoring_node(state: RecommendationState):

    products = state["products"]

    if not products:

        return {
            "scoring_result":
                "No products available for scoring."
        }

    preferences = state["user_preferences"]
    requirements = " ".join(
        str(preferences.get(field, ""))
        for field in ("requirements", "usage")
    ).lower()
    review_analysis = state["review_analysis"].lower()
    max_price = float(preferences.get("max_price", 1000000))
    scored_products = []

    for product in products:
        product_text = f"{product.name} {product.category} {product.description or ''}".lower()
        requested_terms = {
            term for term in requirements.split()
            if len(term) > 3
        }
        matched_terms = sum(term in product_text for term in requested_terms)
        requirement_score = min(40, matched_terms * 10)
        budget_score = 25 if product.price <= max_price else 0
        product_review = review_analysis if product.name.lower() in review_analysis else ""
        review_score = 20 if "positive" in product_review else 10 if product_review else 0
        information_score = 15 if product.description else 5
        total_score = (
            requirement_score
            + budget_score
            + review_score
            + information_score
        )
        scored_products.append((product.name, requirement_score, budget_score, review_score, information_score, total_score))

    scored_products.sort(key=lambda item: item[-1], reverse=True)
    best_product = scored_products[0]
    score_lines = ["PRODUCT SCORES:", ""]

    for name, requirement_score, budget_score, review_score, information_score, total_score in scored_products:
        score_lines.extend([
            f"Product: {name}",
            f"Requirement Score: {requirement_score}",
            f"Budget Score: {budget_score}",
            f"Review Score: {review_score}",
            f"Information Score: {information_score}",
            f"Total Score: {total_score}",
            ""
        ])

    score_lines.extend([
        "BEST PRODUCT:",
        best_product[0],
        "",
        "BEST SCORE:",
        str(best_product[-1]),
        "",
        "REASON:",
        "This product achieved the highest score among the evaluated products."
    ])

    return {
        "scoring_result": "\n".join(score_lines)
    }


# ============================================================
# RANKING AGENT
# ============================================================

def ranking_node(state: RecommendationState):

    result = ranking_agent(
        scoring_result=state["scoring_result"]
    )

    return {
        "ranking_result": result
    }


# ============================================================
# RECOMMENDATION AGENT
# ============================================================

def recommendation_node(state: RecommendationState):

    products = state["products"]

    # --------------------------------------------------------
    # NO PRODUCTS
    # --------------------------------------------------------

    if not products:

        return {
            "final_recommendation": (
                "No matching product was found.\n\n"
                "Please try increasing the budget or changing the product requirements."
            )
        }

    # --------------------------------------------------------
    # PRODUCT INFORMATION
    # --------------------------------------------------------

    product_information = []

    for product in products:

        product_information.append(
            f"""
Name: {product.name}

Category: {product.category}

Price: ₹{product.price}

Description: {product.description}
"""
        )

    product_information_text = "\n".join(
        product_information
    )

    best_match = re.search(
        r"BEST PRODUCT:\s*(.+)",
        state["ranking_result"]
    )
    best_name = best_match.group(1).strip() if best_match else products[0].name
    best_product = next(
        (product for product in products if product.name == best_name),
        products[0]
    )
    review_note = (
        "Customer review information is available."
        if "Average rating:" in state["review_analysis"]
        else "No customer reviews available."
    )
    result = (
        f"Recommended Product:\n{best_product.name}\n\n"
        f"Price:\n₹{best_product.price}\n\n"
        "Why this product:\n"
        "- Matches the requested category and requirements\n"
        f"- Fits within the budget of ₹{state['user_preferences'].get('max_price')}\n"
        f"- {best_product.description or 'Product information is available'}\n\n"
        "Comparison:\n"
        "Selected as the highest-scoring matching product.\n\n"
        f"Potential Concerns:\n- {review_note}\n\n"
        "Final Recommendation:\n"
        f"{best_product.name} is the best matching option from the available products."
    )

    return {
        "final_recommendation": result
    }


# ============================================================
# CREATE WORKFLOW
# ============================================================

workflow = StateGraph(
    RecommendationState
)


# ============================================================
# ADD NODES
# ============================================================

workflow.add_node(
    "user_agent",
    user_node
)

workflow.add_node(
    "product_agent",
    product_node
)

workflow.add_node(
    "review_agent",
    review_node
)

workflow.add_node(
    "scoring_agent",
    scoring_node
)

workflow.add_node(
    "ranking_agent",
    ranking_node
)

workflow.add_node(
    "recommendation_agent",
    recommendation_node
)


# ============================================================
# WORKFLOW CONNECTIONS
# ============================================================

workflow.add_edge(
    START,
    "user_agent"
)

workflow.add_edge(
    "user_agent",
    "product_agent"
)

workflow.add_edge(
    "product_agent",
    "review_agent"
)

workflow.add_edge(
    "review_agent",
    "scoring_agent"
)

workflow.add_edge(
    "scoring_agent",
    "ranking_agent"
)

workflow.add_edge(
    "ranking_agent",
    "recommendation_agent"
)

workflow.add_edge(
    "recommendation_agent",
    END
)


# ============================================================
# COMPILE
# ============================================================

recommendation_graph = workflow.compile()
