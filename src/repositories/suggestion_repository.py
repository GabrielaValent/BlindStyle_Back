# from typing import List, Optional
# from sqlalchemy import select, and_, desc
# from sqlalchemy.orm import Session, joinedload
# from src.models.suggestion import Suggestion
# from src.models.item import Item
# from src.schemas.suggestion import SuggestionCreate
# from datetime import datetime

# class SuggestionRepository:
#     """Repositório para operações com sugestões"""
    
#     def __init__(self, db: Session):
#         self.db = db

#     def create(self, user_id: int, suggestion_data: SuggestionCreate, items: List[Item]) -> Suggestion:
#         """
#         Cria uma nova sugestão
        
#         Args:
#             user_id: ID do usuário
#             suggestion_data: Dados da sugestão
#             items: Lista de itens sugeridos

#         Returns:
#             Suggestion: Sugestão criada
#         """
#         db_suggestion = Suggestion(
#             user_id=user_id,
#             **suggestion_data.model_dump()
#         )
#         db_suggestion.items.extend(items)
        
#         self.db.add(db_suggestion)
#         self.db.commit()
#         self.db.refresh(db_suggestion)
#         return db_suggestion

#     def get_by_id(self, suggestion_id: int, user_id: int) -> Optional[Suggestion]:
#         """
#         Busca uma sugestão por ID
        
#         Args:
#             suggestion_id: ID da sugestão
#             user_id: ID do usuário

#         Returns:
#             Optional[Suggestion]: Sugestão encontrada ou None
#         """
#         return self.db.query(Suggestion).filter(
#             and_(
#                 Suggestion.id == suggestion_id,
#                 Suggestion.user_id == user_id
#             )
#         ).options(joinedload(Suggestion.items)).first()

#     def get_last_suggestion(self, user_id: int) -> Optional[Suggestion]:
#         """
#         Obtém a última sugestão do usuário
        
#         Args:
#             user_id: ID do usuário

#         Returns:
#             Optional[Suggestion]: Última sugestão ou None
#         """
#         return self.db.query(Suggestion).filter(
#             Suggestion.user_id == user_id
#         ).order_by(desc(Suggestion.created_at)).options(
#             joinedload(Suggestion.items)
#         ).first()

#     def list_suggestions(self, user_id: int, skip: int = 0, limit: int = 10) -> List[Suggestion]:
#         """
#         Lista sugestões de um usuário
        
#         Args:
#             user_id: ID do usuário
#             skip: Número de itens para pular
#             limit: Número máximo de itens

#         Returns:
#             List[Suggestion]: Lista de sugestões
#         """
#         return self.db.query(Suggestion).filter(
#             Suggestion.user_id == user_id
#         ).order_by(desc(Suggestion.created_at)).options(
#             joinedload(Suggestion.items)
#         ).offset(skip).limit(limit).all()

#     def delete(self, suggestion_id: int, user_id: int) -> bool:
#         """
#         Remove uma sugestão
        
#         Args:
#             suggestion_id: ID da sugestão
#             user_id: ID do usuário

#         Returns:
#             bool: True se removida com sucesso
#         """
#         suggestion = self.get_by_id(suggestion_id, user_id)
#         if suggestion:
#             self.db.delete(suggestion)
#             self.db.commit()
#             return True
#         return False

from sqlalchemy.orm import Session
from src.models.suggestion import Suggestion

class SuggestionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_suggestion(self, user_id: int, base_item_id: int, generated_data: dict):
        suggestion = Suggestion(
            user_id=user_id,
            base_item_id=base_item_id,
            suggested_items=generated_data["suggested_items"],
            description=generated_data["description"]
        )
        self.db.add(suggestion)
        self.db.commit()
        self.db.refresh(suggestion)
        return suggestion
