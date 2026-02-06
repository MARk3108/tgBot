from typing import Literal
import requests

FoodApiResult = float | Literal["NOT_FOUND", "SERVICE_ERROR"]

def get_food_calories_per_100g(product: str) -> FoodApiResult:
    try:
        response = requests.get(
            "https://world.openfoodfacts.org/cgi/search.pl",
            params={
                "search_terms": product,
                "search_simple": 1,
                "json": 1,
            },
            timeout=10,
        )
        response.raise_for_status()

        products = response.json().get("products", [])
        if not products:
            return "NOT_FOUND"

        kcal = products[0].get("nutriments", {}).get("energy-kcal_100g")
        if kcal is None:
            return "NOT_FOUND"

        return float(kcal)

    except requests.RequestException:
        return "SERVICE_ERROR"
    except (ValueError, KeyError, TypeError):
        return "SERVICE_ERROR"
