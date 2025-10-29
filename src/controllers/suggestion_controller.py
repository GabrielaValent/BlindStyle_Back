# from typing import Optional
# from fastapi import APIRouter, Depends, HTTPException, Query
# from sqlalchemy.orm import Session
# from src.app_services.suggestion_app_service import SuggestionAppService
# from src.core.dependencies import get_suggestion_app_service, get_current_user, get_db
# from src.schemas.suggestion import Suggestion
# from src.schemas.user import User
# from src.schemas.analysis import AnalysisSchema, ClothingAnalysisSchema
# from src.services.suggestion_service import SuggestionService
# from sqlalchemy.orm import Session

# router = APIRouter(prefix="/suggestions", tags=["suggestions"])

# # Novos endpoints

# @router.post("", response_model=Suggestion)
# async def create_suggestion(
#     occasion: str = Query(..., description="Ocasião para a sugestão (ex: trabalho, casual, festa)"),
#     weather: Optional[str] = Query(None, description="Condição climática"),
#     style_preference: Optional[str] = Query(None, description="Preferência de estilo"),
#     current_user: User = Depends(get_current_user),
#     app_service: SuggestionAppService = Depends(get_suggestion_app_service)
# ):
#     """
#     Solicita uma nova sugestão de combinação de roupas
    
#     Args:
#         occasion: Ocasião para a sugestão
#         weather: Condição climática (opcional)
#         style_preference: Preferência de estilo (opcional)
#         current_user: Usuário autenticado
#         app_service: Serviço de sugestões
#     """
#     try:
#         return app_service.suggest_items(
#             user_id=current_user.id,
#             occasion=occasion,
#             weather=weather,
#             style_preference=style_preference
#         )
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))

# @router.get("/last", response_model=Suggestion)
# async def get_last_outfit_suggestion(
#     current_user: User = Depends(get_current_user),
#     app_service: SuggestionAppService = Depends(get_suggestion_app_service)
# ):
#     """
#     Obtém a última sugestão de outfit gerada
    
#     Args:
#         current_user: Usuário autenticado
#         app_service: Serviço de sugestões
#     """
#     try:
#         return app_service.get_last_suggestion(current_user.id)
#     except Exception as e:
#         raise HTTPException(status_code=404, detail=str(e))

# # Endpoints legados

# # @router.get("/get_last_suggestion/{item_id}", response_model=AnalysisSchema, tags=["legacy"])
# # def get_last_suggestion_item(
# #     item_id: int,
# #     app_service: SuggestionAppService = Depends(get_suggestion_app_service),
# #     current_user: User = Depends(get_current_user)
# # ):
# #     """[LEGADO] Obtém última sugestão para um item"""
# #     try:
# #         return app_service.get_last_item_suggestion(int(current_user.id), item_id)
# #     except Exception as e:
# #         raise HTTPException(status_code=404, detail=str(e))

# # @router.post(
# #     "/suggest_item/{clothing_id1}",
# #     response_model=ClothingAnalysisSchema,
# #     tags=["legacy"]
# # )
# # async def suggest_item(
# #     clothing_id1: int,
# #     app_service: SuggestionAppService = Depends(get_suggestion_app_service),
# #     current_user: User = Depends(get_current_user)
# # ):
# #     """[LEGADO] Cria sugestão para um item"""
# #     try:
# #         return await app_service.analyze_single_clothing(int(current_user.id), clothing_id1)
# #     except Exception as e:
# #         raise HTTPException(status_code=400, detail=str(e))

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.app_services.suggestion_app_service import SuggestionAppService
from src.core.dependencies import get_suggestion_app_service, get_current_user, get_db
#from src.schemas.suggestion import SuggestionResponse
from src.schemas.user import User
from src.schemas.item import (
    Item
)

router = APIRouter(prefix="/suggestions", tags=["suggestions"])

@router.post("/generate", response_model=Item)
async def generate_suggestion(
    item: Item,
    current_user: User = Depends(get_current_user),
    app_service: SuggestionAppService = Depends(get_suggestion_app_service),
    db: Session = Depends(get_db)
):
    """
    Gera uma sugestão com base em um item fornecido.
    """
    try:
        suggestion = await app_service.generate_suggestion(user_id=current_user.id, item=item, db=db)
        return suggestion
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
