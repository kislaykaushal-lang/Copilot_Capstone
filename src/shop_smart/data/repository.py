"""Load product records from the packaged local catalog."""

import json
from decimal import Decimal
from math import isfinite
from pathlib import Path
from typing import Any, List, Optional

from shop_smart.models import Availability, Product


_AVAILABILITY_VALUES = ("In Stock", "Out of Stock")
_REQUIRED_FIELDS = (
    "name",
    "description",
    "category",
    "brand",
    "price",
    "rating",
    "availability",
)


def _product_from_record(record: Any, index: int) -> Product:
    if not isinstance(record, dict):
        raise ValueError("Product record {} must be a JSON object.".format(index))

    missing_fields = [field for field in _REQUIRED_FIELDS if field not in record]
    if missing_fields:
        raise ValueError(
            "Product record {} is missing required fields: {}.".format(
                index, ", ".join(missing_fields)
            )
        )

    text_fields = ("name", "description", "category", "brand")
    for field in text_fields:
        if not isinstance(record[field], str):
            raise ValueError(
                "Product record {} field {!r} must be a string.".format(index, field)
            )

    raw_price = record["price"]
    if isinstance(raw_price, bool) or not isinstance(raw_price, (int, Decimal)):
        raise ValueError(
            "Product record {} field 'price' must be a JSON number.".format(index)
        )
    price = Decimal(raw_price)
    if not price.is_finite():
        raise ValueError(
            "Product record {} field 'price' must be finite.".format(index)
        )

    raw_rating = record["rating"]
    if isinstance(raw_rating, bool) or not isinstance(raw_rating, (int, Decimal)):
        raise ValueError(
            "Product record {} field 'rating' must be a JSON number.".format(index)
        )
    decimal_rating = Decimal(raw_rating)
    if not decimal_rating.is_finite():
        raise ValueError(
            "Product record {} field 'rating' must be finite.".format(index)
        )
    rating = float(decimal_rating)
    if not isfinite(rating):
        raise ValueError(
            "Product record {} field 'rating' must be finite as a float.".format(index)
        )

    availability = record["availability"]
    if availability not in _AVAILABILITY_VALUES:
        raise ValueError(
            "Product record {} field 'availability' must be 'In Stock' or "
            "'Out of Stock'.".format(index)
        )

    return Product(
        name=record["name"],
        description=record["description"],
        category=record["category"],
        brand=record["brand"],
        price=price,
        rating=rating,
        availability=availability,  # type: ignore[arg-type]
    )


def load_products(data_path: Optional[Path] = None) -> List[Product]:
    """Load and validate products from the packaged catalog or a supplied JSON file.

    File-not-found, JSON syntax, and record validation errors are deliberately
    allowed to propagate so callers can distinguish data-access failures.
    """
    catalog_path = data_path or Path(__file__).with_name("products.json")
    catalog_text = catalog_path.read_text(encoding="utf-8")
    records = json.loads(catalog_text, parse_float=Decimal)
    if not isinstance(records, list):
        raise ValueError("Product catalog must be a JSON array.")

    return [_product_from_record(record, index) for index, record in enumerate(records)]
