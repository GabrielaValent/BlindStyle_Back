# from typing import List, Optional
# from sqlalchemy import desc
# from sqlalchemy.orm import Session
# import google.generativeai as genai
# import random
# from src.repositories.suggestion_repository import SuggestionRepository
# from src.repositories.item_repository import ItemRepository
# from src.schemas.suggestion import SuggestionCreate
# from src.models.item import Item
# from src.schemas.item import ItemStatus
# from src.core.config.settings import settings
# from src.core.exceptions import ServiceError
# from src.schemas.analysis import ClothingAnalysisSchema as ClothingAnalysisEntity, AnalysisSchema as AnalysisEntity
# #from src.services.item_service import get_clothing_item
# from src.schemas.analysis import AnalysisSchema

# class SuggestionService:
#     """Serviço para gerenciamento de sugestões de roupas"""

#     def __init__(
#         self,
#         suggestion_repository: SuggestionRepository,
#         item_repository: ItemRepository,
#         db: Session  # Para compatibilidade com código legado
#     ):
#         self.suggestion_repository = suggestion_repository
#         self.item_repository = item_repository
#         self.db = db

#     def suggest_items(self, user_id: int, suggestion_data: SuggestionCreate):
#         """
#         Gera uma nova sugestão de itens com base em critérios
        
#         Args:
#             user_id: ID do usuário
#             suggestion_data: Critérios para sugestão

#         Returns:
#             Suggestion: Sugestão criada com itens

#         Raises:
#             ServiceError: Se não houver itens suficientes
#         """
#         # Obtém todos os itens ativos do usuário
#         items, _ = self.item_repository.list_items(
#             user_id=user_id,
#             status=ItemStatus.ACTIVE
#         )
        
#         if not items:
#             raise ServiceError("Nenhum item disponível para sugestão")
            
#         # Filtra itens por critérios
#         filtered_items = self._filter_items_by_criteria(
#             items,
#             suggestion_data.occasion,
#             suggestion_data.weather,
#             suggestion_data.style_preference
#         )
        
#         if not filtered_items:
#             raise ServiceError(
#                 "Nenhum item encontrado para os critérios especificados"
#             )
            
#         # Seleciona itens para a sugestão
#         selected_items = self._select_items_for_outfit(filtered_items)
        
#         if not selected_items:
#             raise ServiceError(
#                 "Não foi possível criar uma combinação adequada"
#             )
            
#         # Cria a sugestão
#         suggestion = self.suggestion_repository.create(
#             user_id=user_id,
#             suggestion_data=suggestion_data,
#             items=selected_items
#         )
        
#         # Gera análise da combinação usando Gemini
#         suggestion.analysis = self._generate_outfit_analysis(selected_items)
#         return suggestion

#     def _filter_items_by_criteria(
#         self,
#         items: List[Item],
#         occasion: str,
#         weather: Optional[str],
#         style_preference: Optional[str]
#     ) -> List[Item]:
#         """Filtra itens pelos critérios fornecidos"""
#         filtered_items = []
        
#         for item in items:
#             # Critérios de filtragem baseados em tags
#             item_tags = set(tag.lower() for tag in item.tags)
#             occasion_match = occasion.lower() in item_tags
#             weather_match = True if not weather else weather.lower() in item_tags
#             style_match = True if not style_preference else style_preference.lower() in item_tags
            
#             if occasion_match and weather_match and style_match:
#                 filtered_items.append(item)
                
#         return filtered_items

#     def _select_items_for_outfit(self, items: List[Item]) -> List[Item]:
#         """
#         Seleciona itens para formar uma combinação
#         """
#         outfit_items = []
#         categories_needed = {
#             "parte_superior": ["camiseta", "camisa", "blusa", "blazer"],
#             "parte_inferior": ["calça", "saia", "shorts"],
#             "calçado": ["sapato", "tênis", "sandália"]
#         }
        
#         # Para cada tipo de peça necessária
#         for category_type, possible_categories in categories_needed.items():
#             # Filtra itens da categoria atual
#             category_items = [
#                 item for item in items 
#                 if any(cat in item.category.lower() for cat in possible_categories)
#             ]
            
#             # Se houver itens disponíveis, seleciona um aleatoriamente
#             if category_items:
#                 selected_item = random.choice(category_items)
#                 outfit_items.append(selected_item)
                
#         return outfit_items

#     def _generate_outfit_analysis(self, items: List[Item]) -> str:
#         """Gera análise da combinação usando Gemini"""
#         # Cria prompt com descrição dos itens
#         items_desc = "\n".join(
#             f"- {item.category}: {item.name} ({item.color})" 
#             for item in items
#         )
        
#         prompt = f"""
#         Como um especialista em moda, analise a seguinte combinação de roupas:
        
#         {items_desc}
        
#         Gere uma análise concisa (máximo 300 caracteres) sobre a harmonização das peças,
#         considerando cores, estilos e ocasiões adequadas.
#         """

#         genai.configure(api_key=settings.GEMINI_KEY)
#         model = genai.GenerativeModel("gemini-1.5-flash")
#         response = model.generate_content(prompt)
#         return response.text

#     # Métodos de compatibilidade com código legado

#     def get_last_suggestion(self, db: Session, item_id: int, user_id: int):
#         """Método legado: Obtém última análise de item"""
#         #item = get_clothing_item(db, item_id, user_id)
#         clothing_analysis = db.query(ClothingAnalysisEntity).filter(
#             (ClothingAnalysisEntity.clothing_id1 == item_id) | 
#             (ClothingAnalysisEntity.clothing_id2 == item_id)
#         ).order_by(desc(ClothingAnalysisEntity.id)).first()

#         if not clothing_analysis:
#             raise ServiceError("Clothing Analysis not found")
        
#         analysis = db.query(AnalysisEntity).filter(
#             AnalysisEntity.id == clothing_analysis.analysis_id
#         ).first()

#         if not analysis:
#             raise ServiceError("Analysis not found")

#         return self._analysis_entity_to_schema(analysis)

#     def _analysis_entity_to_schema(self, analysis: AnalysisEntity) -> AnalysisSchema:
#         """Método legado: Converte entidade para schema"""
#         return AnalysisSchema(
#             analysis=analysis.analysis
#         )

#     def post_single_clothing_analysis(
#         self,
#         db: Session,
#         user_id: int,
#         clothing_id1: int
#     ) -> ClothingAnalysisEntity:
#         """Método legado: Cria análise para um item"""
#         #item1 = get_clothing_item(db, clothing_id1, user_id)
#         #parts = item1.description.split(".")
#         #first_two_parts = ".".join(parts[:2])
#         prompt = f"""
#         You are an AI with expertise in clothing styles and combinations.
#         Given the following clothing characteristics: #{first_two_parts}
#         generate a response of maximum 300 characters in a single paragraph,
#         not topics, suggesting great style combinations
#         """

#         genai.configure(api_key=settings.GEMINI_KEY)
#         model = genai.GenerativeModel("gemini-1.5-flash")
#         response = model.generate_content(prompt)
#         analysis_description = response.text

#         analysis = AnalysisEntity(
#             analysis=analysis_description
#         )
#         db.add(analysis)
#         db.flush()

#         clothing_analysis = ClothingAnalysisEntity(
#             clothing_id1=clothing_id1,
#             clothing_id2=None,
#             analysis_id=analysis.id
#         )
#         db.add(clothing_analysis)
#         db.commit()
#         db.refresh(clothing_analysis)   

#         return clothing_analysis

from sqlalchemy.orm import Session
from src.repositories.item_repository import ItemRepository
from src.repositories.suggestion_repository import SuggestionRepository
from src.models.suggestion_model_loader import SuggestionModel
from src.schemas.item import ItemBase
#from src.schemas.suggestion import SuggestionResponse
from src.core.exceptions import ServiceError

class SuggestionService:
    def __init__(self, suggestion_repository: SuggestionRepository, item_repository: ItemRepository):
        self.suggestion_repository = suggestion_repository
        self.item_repository = item_repository
        self.model = SuggestionModel()  # Carrega modelo .pth apenas uma vez

    def generate_suggestion(self, user_id: int, item: ItemBase, db: Session): #-> SuggestionResponse:
        """
        Gera uma sugestão com base em um item usando o modelo treinado (.pth)
        """
        # Busca o item no banco se for necessário confirmar existência
        item_db = self.item_repository.get_by_id(db, item.id)
        if not item_db:
            raise ServiceError("Item não encontrado")

        # Gera a sugestão com base no modelo
        suggestion_data = self.model.predict(item_db)

        # Salva sugestão no banco
        suggestion = self.suggestion_repository.create_suggestion(
            db=db,
            user_id=user_id,
            base_item_id=item_db.id,
            generated_data=suggestion_data
        )

        return ItemBase(
            id=suggestion.id,
            user_id=suggestion.user_id,
            base_item=item_db.name,
            suggested_items=suggestion_data["suggested_items"],
            description=suggestion_data["description"]
        )
