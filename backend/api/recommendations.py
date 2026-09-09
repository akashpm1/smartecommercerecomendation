
from fastapi import APIRouter, HTTPException

from ai.workflow.graph import recommendation_graph


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)


@router.post("/generate")
def generate_recommendation(query: str):

    if not query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    try:

        result = recommendation_graph.invoke(
            {
                "user_query": query,
                "user_preferences": {},
                "products": [],
                "review_analysis": "",
                "product_scores": "",
                "ranking_result": "",
                "scoring_result": "",
                "final_recommendation": ""
            }
        )

        products = []

        for product in result.get(
            "products",
            []
        ):

            products.append(
                {
                    "id": product.id,
                    "name": product.name,
                    "category": product.category,
                    "price": product.price,
                    "description": product.description,
                    "image_url": product.image_url
                    ,"source_url": product.source_url
                }
            )

        return {
            "success": True,

            "user_preferences": result.get(
                "user_preferences",
                {}
            ),

            "products": products,

            "review_analysis": result.get(
                "review_analysis",
                ""
            ),

            "product_scores": result.get(
                "scoring_result",
                ""
            ),

            "ranking_result": result.get(
                "ranking_result",
                ""
            ),

            "final_recommendation": result.get(
                "final_recommendation",
                ""
            )
        }

    except Exception as e:

        print(
            "Recommendation Error:",
            str(e)
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
