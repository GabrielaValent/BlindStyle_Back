from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional
from src.schemas.item import Item

class SuggestionBase(BaseModel):
    """Schema base para sugestões"""
    occasion: str = Field(..., description="Ocasião para a sugestão (ex: trabalho, casual, festa)")
    weather: Optional[str] = Field(None, description="Condição climática considerada")
    style_preference: Optional[str] = Field(None, description="Preferência de estilo")

class SuggestionCreate(SuggestionBase):
    """Schema para criação de sugestão"""
    pass

class Suggestion(SuggestionBase):
    """Schema completo de sugestão com itens recomendados"""
    id: int = Field(..., description="ID único da sugestão")
    user_id: int = Field(..., description="ID do usuário")
    items: List[Item] = Field(..., description="Lista de itens sugeridos")
    created_at: datetime = Field(..., description="Data de criação")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "occasion": "trabalho",
                "weather": "frio",
                "style_preference": "formal",
                "user_id": 1,
                "items": [
                    {
                        "id": 1,
                        "name": "Blazer Preto",
                        "description": "Blazer formal de lã",
                        "category": "blazer",
                        "color": "preto",
                        "image_url": "https://example.com/images/blazer.jpg",
                        "tags": ["formal", "inverno"],
                        "user_id": 1,
                        "status": "active",
                        "created_at": "2025-10-14T10:00:00",
                        "updated_at": "2025-10-14T10:00:00"
                    }
                ],
                "created_at": "2025-10-14T10:00:00"
            }
        }