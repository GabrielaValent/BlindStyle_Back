"""Modelos do banco de dados"""
from src.models.base import Base
from src.models.user import User, AuthProvider
from src.models.item import Item
from src.models.suggestion import Suggestion, suggestion_items
from src.models.analysis import Analysis, ClothingAnalysis

__all__ = [
    "Base",
    "User",
    "AuthProvider",
    "Item",
    "Suggestion",
    "suggestion_items",
    "Analysis",
    "ClothingAnalysis",
]