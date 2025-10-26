from enum import Enum
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional


class PredictionSchema(BaseModel):
    """
    Schema para as predições brutas do modelo
    """
    gender_output: List[str] = Field(..., description="Predição do gênero da peça")
    gender_confidence: List[float] = Field(..., description="Nível de confiança da predição de gênero")
    subCategory_output: List[str] = Field(..., description="Predição da subcategoria")
    subCategory_confidence: List[float] = Field(..., description="Nível de confiança da subcategoria")
    articleType_output: List[str] = Field(..., description="Tipo do artigo")
    articleType_confidence: List[float] = Field(..., description="Nível de confiança do tipo do artigo")
    baseColour_output: List[str] = Field(..., description="Cor base da peça")
    baseColour_confidence: List[float] = Field(..., description="Nível de confiança da cor base")
    usage_output: List[str] = Field(..., description="Uso sugerido da peça")
    usage_confidence: List[float] = Field(..., description="Nível de confiança do uso sugerido")
    
    class Config:
        from_attributes = True


class DescriptionAttributesSchema(BaseModel):
    """
    Schema para os atributos formatados da descrição
    """
    description: str = Field(..., description="Descrição textual completa da peça")
    certain: List[str] = Field(..., description="Atributos com alta confiança")
    incertain: List[str] = Field(..., description="Atributos com baixa confiança")
    
    class Config:
        from_attributes = True
        schema_extra = {
            "example": {
                "description": "This clothing article is a blue t-shirt. It's also probably casual, but I'm not sure.",
                "certain": ["blue", "t-shirt"],
                "incertain": ["casual"]
            }
        }


class DescriptionReturnSchema(BaseModel):
    """
    Schema de retorno da API de descrição
    """
    predictions: List[DescriptionAttributesSchema] = Field(..., description="Lista de predições formatadas")
    
    class Config:
        from_attributes = True


class DescriptionRequestSchema(BaseModel):
    """
    Schema para requisição de descrição
    """
    input: str = Field(..., description="Imagem em formato base64")
    
    
    
    
    
    
    















class ItemCategory(str, Enum):
  TOPS = "tops"
  BOTTOMS = "bottoms"
  SHOES = "shoes"
  OTHERS = "others"

class ItemUsage(str, Enum):
  CASUAL = "casual"
  FORMAL = "formal"
  BUSINESS = "business"
  SPORTSWEAR = "sportswear"
  SLEEPWEAR = "sleepwear"
  OUTERWEAR = "outerwear"
  PARTY = "party"
  WORKWEAR = "workwear"

class ItemTexture(str, Enum):
  COTTON = "cotton"
  DENIM = "denim"
  LEATHER = "leather"
  POLYESTER = "polyester"
  WOOL = "wool"
  SILK = "silk"
  LINEN = "linen"
  KNIT = "knit"
  SUEDE = "suede"
  NYLON = "nylon"
  FLEECE = "fleece"
  VELVET = "velvet"
  MESH = "mesh"
  OTHERS = "others"

class ItemPrint(str, Enum):
  STRIPED = "striped"
  ANIMAL = "animal"
  FLORAL = "floral"
  PLAID = "plaid"
  PLAIN = "plain"
  ABSTRACT = "abstract"
  LOGO = "logo"
  GRAPHIC = "graphic"

class ClothingFeatures(BaseModel):
  category: ItemCategory
  item_type: str
  primary_color: str
  usage: ItemUsage
  texture: ItemTexture
  print_category: ItemPrint

class FeatureExtractionRequest(BaseModel):
  image_base64: Optional[str] = Field(None, description="Imagem em base64")
  image_url: Optional[str] = Field(None, description="URL da imagem")

class FeatureExtractionResponse(BaseModel):
  success: bool
  description: str
  features: Optional[ClothingFeatures] = None