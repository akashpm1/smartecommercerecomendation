def product_agent(
    db,
    category: str,
    max_price: float,
    min_price: float = 0,
    product_type: str = ""
):
    """
    Find products matching the user's category and budget.
    Returns all matching products.
    """

    return db.find_products(
        category=category,
        max_price=max_price,
        min_price=min_price,
        product_type=product_type,
    )