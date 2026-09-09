"""Import publicly exposed Flipkart product metadata at a conservative rate."""

import argparse
import json
import re
import time
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import quote, urljoin

import requests
from bs4 import BeautifulSoup
from database import SessionLocal
from models.product import Product
from models.review import Review


CATEGORIES = {
    "smartphones": "smartphones",
    "laptops": "laptops",
    "headphones": "headphones",
    "tvs": "televisions",
    "cameras": "cameras",
    "home-appliances": "home-appliances"
}
SUPPLEMENTAL_SMARTPHONE_SEARCHES = (
    "redmi smartphone",
    "vivo smartphone",
    "apple iphone",
    "motorola smartphone",
    "nokia smartphone",
    "samsung smartphone",
    "lava smartphone",
    "reliance jio smartphone",
    "realme smartphone",
    "oneplus smartphone",
    "oppo smartphone",
    "poco smartphone",
    "pixel smartphone",
    "infinix smartphone",
)
SUPPLEMENTAL_HEADPHONE_SEARCHES = (
    "boat headphones",
    "jbl headphones",
    "bose headphones",
    "sennheiser headphones",
    "skullcandy headphones",
    "noise headphones",
    "wireless earbuds",
    "gaming headphones",
)
SUPPLEMENTAL_TV_SEARCHES = (
    "samsung tv",
    "lg tv",
    "sony tv",
    "oneplus tv",
    "tcl tv",
    "xiaomi tv",
    "mi tv",
    "vu tv",
    "hisense tv",
    "smart tv",
    "4k tv",
)
SUPPLEMENTAL_CAMERA_SEARCHES = (
    "canon camera",
    "nikon camera",
    "sony camera",
    "fujifilm camera",
    "gopro camera",
    "panasonic camera",
    "olympus camera",
    "kodak camera",
    "mirrorless camera",
    "action camera",
)
SUPPLEMENTAL_HOME_APPLIANCE_SEARCHES = (
    "washing machine",
    "refrigerator",
    "air conditioner",
    "microwave oven",
    "air cooler",
    "water purifier",
    "vacuum cleaner",
)


@dataclass
class ScrapedProduct:
    name: str
    category: str
    price: float
    description: str
    image_url: str | None = None
    source_url: str | None = None
    average_rating: float | None = None
    review_count: int = 0


@dataclass
class ScrapedReview:
    product_id: int
    rating: int
    comment: str
    user_id: int = 0


def _json_ld_products(soup: BeautifulSoup, category: str) -> Iterable[ScrapedProduct]:
    for script in soup.select('script[type="application/ld+json"]'):
        try:
            payload = json.loads(script.string or "")
        except json.JSONDecodeError:
            continue

        entries = payload if isinstance(payload, list) else [payload]
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            entry_type = entry.get("@type")
            if entry_type != "Product" and not (
                isinstance(entry_type, list) and "Product" in entry_type
            ):
                continue
            offers = entry.get("offers", {})
            price = offers.get("price") if isinstance(offers, dict) else None
            if not entry.get("name") or price is None:
                continue
            try:
                numeric_price = float(str(price).replace(",", ""))
            except ValueError:
                continue
            yield ScrapedProduct(
                name=str(entry["name"])[:200],
                category=category,
                price=numeric_price,
                description=str(entry.get("description") or "")[:2000],
                image_url=str(entry.get("image") or "")[:1000] or None,
                source_url=str(
                    entry.get("url")
                    or (offers.get("url") if isinstance(offers, dict) else "")
                    or ""
                )[:1000] or None,
                average_rating=_aggregate_rating(entry),
                review_count=_review_count(entry),
            )


def _visible_products(soup: BeautifulSoup, category: str) -> Iterable[ScrapedProduct]:
    seen_names = set()
    for link in soup.find_all("a", href=re.compile(r"/p/")):
        name = link.get_text(" ", strip=True)
        card = link.parent
        text = card.get_text(" ", strip=True) if card else name
        image = link.find("img") or (card.find("img") if card else None)
        price_match = re.search(r"₹\s*([\d,]+)", text)
        rating_match = re.search(r"\b([1-5](?:\.\d)?)\s+[\d,]+\s+Ratings?", text, re.I)
        review_match = re.search(r"([\d,]+)\s*Ratings?\s*&\s*([\d,]+)\s*Reviews?", text, re.I)
        if not name or not price_match or name in seen_names:
            continue
        seen_names.add(name)
        yield ScrapedProduct(
            name=name[:200],
            category=category,
            price=float(price_match.group(1).replace(",", "")),
            description=text[:2000],
            image_url=(image.get("src") or image.get("data-src")) if image else None,
            source_url=urljoin("https://www.flipkart.com", link.get("href", "")) or None,
            average_rating=float(rating_match.group(1)) if rating_match else None,
            review_count=int(review_match.group(2).replace(",", "")) if review_match else 0,
        )


def _aggregate_rating(entry: dict) -> float | None:
    rating = entry.get("aggregateRating")
    try:
        value = float(rating.get("ratingValue")) if isinstance(rating, dict) else None
        return value if value and 1 <= value <= 5 else None
    except (TypeError, ValueError):
        return None


def _review_count(entry: dict) -> int:
    rating = entry.get("aggregateRating")
    try:
        return int(rating.get("reviewCount", 0)) if isinstance(rating, dict) else 0
    except (TypeError, ValueError):
        return 0


def fetch_category(category_key: str, timeout: int = 20) -> list[ScrapedProduct]:
    return fetch_query(CATEGORIES[category_key], category_key.title(), timeout)


def fetch_query(search_term: str, category: str, timeout: int = 20) -> list[ScrapedProduct]:
    query = quote(search_term)
    response = requests.get(
        f"https://www.flipkart.com/search?q={query}",
        headers={"User-Agent": "Mozilla/5.0 (compatible; ProductImporter/1.0)"},
        timeout=timeout,
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    products = list(_json_ld_products(soup, category))
    if not products:
        products = list(_visible_products(soup, category))
    return products


def fetch_reviews(url: str, product_id: int, timeout: int = 20) -> list[ScrapedReview]:
    if not url:
        return []
    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; ProductImporter/1.0)"},
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.RequestException:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    reviews = []
    for script in soup.select('script[type="application/ld+json"]'):
        try:
            payload = json.loads(script.string or "")
        except json.JSONDecodeError:
            continue
        entries = payload if isinstance(payload, list) else [payload]
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            for review in entry.get("review", []) if isinstance(entry.get("review"), list) else [entry.get("review")]:
                if not isinstance(review, dict) or not review.get("reviewBody"):
                    continue
                try:
                    rating = round(float(review.get("reviewRating", {}).get("ratingValue", 0)))
                except (AttributeError, TypeError, ValueError):
                    continue
                if 1 <= rating <= 5:
                    reviews.append(ScrapedReview(product_id, rating, str(review["reviewBody"])[:2000]))

    if reviews:
        return reviews[:5]

    for block in soup.select("div, span"):
        text = block.get_text(" ", strip=True)
        if len(text) < 30 or len(text) > 1000:
            continue
        rating_match = re.search(r"\b([1-5])\s*(?:out of 5|/5)\b", text, re.I)
        if rating_match:
            reviews.append(ScrapedReview(product_id, int(rating_match.group(1)), text[:2000]))
        if len(reviews) >= 5:
            break
    return reviews


def save_products(products: Iterable[ScrapedProduct]) -> int:
    db = SessionLocal()
    saved = 0
    try:
        for scraped in products:
            product_id = db.upsert_product(Product(
                name=scraped.name,
                category=scraped.category,
                price=scraped.price,
                description=scraped.description,
                image_url=scraped.image_url,
                source_url=scraped.source_url or (
                    f"https://www.flipkart.com/search?q={quote(scraped.name)}"
                ),
            ))
            if scraped.average_rating and scraped.review_count:
                db.upsert_review(ScrapedReview(
                    product_id=product_id,
                    rating=round(scraped.average_rating),
                    comment=(
                        f"Public listing summary: {scraped.average_rating:.1f}/5 "
                        f"from {scraped.review_count:,} customer ratings. "
                        "Individual review text was not available in the listing."
                    ),
                ))
            for review in fetch_reviews(scraped.source_url or "", product_id):
                db.upsert_review(review)
            saved += 1
        return saved
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--categories",
        nargs="+",
        choices=sorted(CATEGORIES),
        default=sorted(CATEGORIES),
    )
    parser.add_argument("--delay", type=float, default=3.0)
    args = parser.parse_args()

    total = 0
    for index, category in enumerate(args.categories):
        try:
            products = fetch_category(category)
            saved = save_products(products)
            if category == "smartphones":
                for search_term in SUPPLEMENTAL_SMARTPHONE_SEARCHES:
                    saved += save_products(fetch_query(search_term, "Smartphones"))
            if category == "headphones":
                for search_term in SUPPLEMENTAL_HEADPHONE_SEARCHES:
                    saved += save_products(fetch_query(search_term, "Headphones"))
            if category == "tvs":
                for search_term in SUPPLEMENTAL_TV_SEARCHES:
                    saved += save_products(fetch_query(search_term, "Tvs"))
            if category == "cameras":
                for search_term in SUPPLEMENTAL_CAMERA_SEARCHES:
                    saved += save_products(fetch_query(search_term, "Cameras"))
            if category == "home-appliances":
                for search_term in SUPPLEMENTAL_HOME_APPLIANCE_SEARCHES:
                    saved += save_products(fetch_query(search_term, "Home-Appliances"))
            total += saved
            print(f"{category}: found {len(products)}, saved {saved}")
        except requests.HTTPError as error:
            print(f"{category}: stopped because the site rejected the request ({error})")
        except requests.RequestException as error:
            print(f"{category}: request failed ({error})")
        if index < len(args.categories) - 1:
            time.sleep(max(0, args.delay))

    print(f"Total products saved: {total}")


if __name__ == "__main__":
    main()