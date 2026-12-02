"""Catalog quality rating data class."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class CatalogQualityDimensionScore:
    """Average score for one MQA dimension, with associated percentage."""

    id: str
    score: int
    percentage: int


@dataclass
class CatalogQualityScore:
    """Data class with quality assessment score and associated percentage.

    Averages over all of the organization's scored datasets, in total and per dimension.
    """

    score: Optional[int]
    percentage: Optional[int]
    dimensions: List[CatalogQualityDimensionScore] = field(default_factory=list)
