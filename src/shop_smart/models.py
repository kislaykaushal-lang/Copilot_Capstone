"""Typed records shared by ShopSmart application components."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal


Availability = Literal["In Stock", "Out of Stock"]


@dataclass(frozen=True)
class Product:
    """A product record used by discovery and presentation components."""

    name: str
    description: str
    category: str
    brand: str
    price: Decimal
    rating: float
    availability: Availability
