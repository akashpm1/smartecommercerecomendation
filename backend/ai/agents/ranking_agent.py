import re


def ranking_agent(scoring_result: str) -> str:

    pattern = re.compile(
        r"Product:\s*(.+?)\s*"
        r"(?:\((?:₹|Rs\.?)\s*[\d,]+(?:\.\d+)?\))?\s*\n"
        r"Requirement Score:\s*\d+.*?\n"
        r"Budget Score:\s*\d+.*?\n"
        r"Review Score:\s*\d+.*?\n"
        r"Information Score:\s*\d+.*?\n"
        r"Total Score:\s*(\d+)",
        re.IGNORECASE | re.DOTALL
    )

    matches = pattern.findall(scoring_result)

    if not matches:
        return (
            "PRODUCT RANKING:\n\n"
            "No valid product scores were found.\n\n"
            "BEST PRODUCT:\n"
            "None\n\n"
            "BEST SCORE:\n"
            "0"
        )

    products = []

    for product_name, score in matches:

        product_name = product_name.strip()
        score = int(score)

        products.append(
            {
                "name": product_name,
                "score": score
            }
        )

    products.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    output = []

    output.append("PRODUCT RANKING:\n")

    for index, product in enumerate(
        products,
        start=1
    ):

        output.append(
            f"{index}. Product: {product['name']}\n"
            f"   Score: {product['score']}\n"
        )

    best = products[0]

    output.append(
        "BEST PRODUCT:"
    )

    output.append(
        best["name"]
    )

    output.append("")

    output.append(
        "BEST SCORE:"
    )

    output.append(
        str(best["score"])
    )

    output.append("")

    output.append(
        "REASON:"
    )

    output.append(
        "This product achieved the highest score "
        "among the evaluated products."
    )

    return "\n".join(output)