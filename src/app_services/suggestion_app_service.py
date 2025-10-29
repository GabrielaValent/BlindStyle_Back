# from typing import List, Optional
# from src.services.suggestion_service import SuggestionService
# from src.schemas.suggestion import (
#     SuggestionCreate,
#     Suggestion
# )

# class SuggestionAppService:
#     """Serviço de aplicação para gerenciamento de sugestões"""

#     def __init__(self, suggestion_service: SuggestionService):
#         self.suggestion_service = suggestion_service

#     def suggest_items(
#         self, 
#         user_id: int,
#         occasion: str,
#         weather: Optional[str] = None,
#         style_preference: Optional[str] = None
#     ) -> Suggestion:
#         """
#         Solicita uma sugestão de combinação de roupas
        
#         Args:
#             user_id: ID do usuário
#             occasion: Ocasião para a sugestão
#             weather: Condição climática (opcional)
#             style_preference: Preferência de estilo (opcional)

#         Returns:
#             Suggestion: Sugestão criada com itens e análise
#         """
#         suggestion_data = SuggestionCreate(
#             occasion=occasion,
#             weather=weather,
#             style_preference=style_preference
#         )
        
#         suggestion = self.suggestion_service.suggest_items(
#             user_id=user_id,
#             suggestion_data=suggestion_data
#         )
        
#         return Suggestion.model_validate(suggestion)

#     def get_last_suggestion(self, user_id: int) -> Suggestion:
#         """
#         Obtém a última sugestão do usuário
        
#         Args:
#             user_id: ID do usuário

#         Returns:
#             Suggestion: Última sugestão gerada
#         """
#         suggestion = self.suggestion_service.get_last_suggestion(user_id)
#         return Suggestion.model_validate(suggestion)

#     def get_last_item_suggestion(self, user_id: int, item_id: int):
#         """
#         [LEGADO] Obtém última análise para um item
        
#         Args:
#             user_id: ID do usuário
#             item_id: ID do item
            
#         Returns:
#             AnalysisSchema: Última análise do item
#         """
#         return self.suggestion_service.get_last_suggestion(item_id, user_id)

#     async def analyze_single_clothing(self, user_id: int, clothing_id: int):
#         """
#         [LEGADO] Cria uma análise para um item
        
#         Args:
#             user_id: ID do usuário
#             clothing_id: ID do item
            
#         Returns:
#             ClothingAnalysis: Análise criada
#         """
#         return await self.suggestion_service.post_single_clothing_analysis(user_id, clothing_id)

from sqlalchemy.orm import Session
from src.services.suggestion_service import SuggestionService
from src.schemas.item import ItemBase
#from src.schemas.suggestion import SuggestionResponse

class SuggestionAppService:
    def __init__(self, suggestion_service: SuggestionService):
        self.suggestion_service = suggestion_service

    async def generate_suggestion(self, user_id: int, item: ItemBase, db: Session):# -> SuggestionResponse:
        """
        Aplica regras de negócio e chama o serviço para gerar uma sugestão.
        """
        # Pode adicionar lógica extra aqui (ex: logs, filtros, cache)
        suggestion = self.suggestion_service.generate_suggestion(user_id=user_id, item=item, db=db)
        return suggestion
