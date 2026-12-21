import json
from dataclasses import fields
from decimal import Decimal
from pathlib import Path
from typing import get_type_hints

import pytest

from shop_smart.data.repository import load_products
from shop_smart.models import Availability, Product


def test_product_record_has_typed_discovery_fields() -> None:
    expected_fields = {
        "name",
        "description",
        "category",
        "brand",
        "price",
        "rating",
        "availability",
    }

    assert {field.name for field in fields(Product)} == expected_fields
    assert get_type_hints(Product) == {
        "name": str,
        "description": str,
        "category": str,
        "brand": str,
        "price": Decimal,
        "rating": float,
        "availability": Availability,
    }


def test_load_products_returns_representative_records_with_exact_prices() -> None:
    products = load_products()

    assert len(products) >= 11
    assert all(isinstance(product, Product) for product in products)
    assert all(
        isinstance(value, str)
        for product in products
        for value in (
            product.name,
            product.description,
            product.category,
            product.brand,
        )
    )
    assert all(isinstance(product.price, Decimal) for product in products)
    assert all(isinstance(product.rating, float) for product in products)
    assert all(
        product.availability in ("In Stock", "Out of Stock") for product in products
    )
    assert products[0].price == Decimal("4999.00")
    assert {product.category for product in products} >= {
        "Electronics",
        "Clothing",
        "Home & Kitchen",
        "Books",
    }
    assert {product.brand for product in products} >= {"SoundWave", "HomeCraft"}


def test_load_products_only_accepts_supported_availability_values(
    tmp_path: Path,
) -> None:
    record = {
        "name": "Sample",
        "description": "Sample description",
        "category": "Books",
        "brand": "Maple Press",
        "price": 10.25,
        "rating": 4.0,
        "availability": "Backordered",
    }
    catalog_path = tmp_path / "products.json"
    catalog_path.write_text(json.dumps([record]), encoding="utf-8")

    with pytest.raises(ValueError, match="availability"):
        load_products(catalog_path)


def test_load_products_rejects_rating_that_overflows_float(tmp_path: Path) -> None:
    catalog_path = tmp_path / "products.json"
    catalog_path.write_text(
        '[{"name":"Sample","description":"Sample description",'
        '"category":"Books","brand":"Maple Press","price":10.25,'
        '"rating":1e9999,"availability":"In Stock"}]',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="rating.*finite as a float"):
        load_products(catalog_path)


def test_load_products_preserves_exact_fractional_json_price(tmp_path: Path) -> None:
    catalog_path = tmp_path / "products.json"
    catalog_path.write_text(
        '[{"name":"Sample","description":"Sample description",'
        '"category":"Books","brand":"Maple Press","price":0.10,'
        '"rating":4.0,"availability":"In Stock"}]',
        encoding="utf-8",
    )

    products = load_products(catalog_path)

    assert products[0].price == Decimal("0.10")


def test_load_products_surfaces_missing_catalog(tmp_path: Path) -> None:
    missing_path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        load_products(missing_path)


def test_load_products_surfaces_malformed_json(tmp_path: Path) -> None:
    malformed_path = tmp_path / "malformed.json"
    malformed_path.write_text('[{"name":', encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_products(malformed_path)


def test_load_products_surfaces_invalid_record_schema(tmp_path: Path) -> None:
    catalog_path = tmp_path / "products.json"
    catalog_path.write_text(json.dumps([{"name": "Incomplete"}]), encoding="utf-8")

    with pytest.raises(ValueError, match="missing required fields"):
        load_products(catalog_path)
