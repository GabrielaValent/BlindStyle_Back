import base64
from typing import List, Optional, Tuple, Dict
from src.repositories.item_repository import ItemRepository
from src.schemas.item import (
    ItemCreate, ItemUpdate, ItemStatus,
    ClothingItemSchema, CompleteClothingItemSchema
)
from src.models.item import Item
from src.core.exceptions import ServiceError


class ItemService:
    def __init__(self, repository: ItemRepository):
        self.repository = repository

    def _encode_image_url(self, image_url: str) -> str:
        try:
            base64.b64decode(image_url)
            return image_url
        except:
            return image_url
            
    def _decode_image_url(self, image_url: str) -> str:
        try:
            return base64.b64decode(image_url).decode('utf-8')
        except:
            return image_url

    def create_item(self, user_id: int, item_data: ItemCreate) -> Item:
        item_dict = item_data.model_dump()
        item_dict['image_url'] = self._decode_image_url(item_dict['image_url'])
        
        return self.repository.create(user_id, ItemCreate(**item_dict))

    def get_item(self, item_id: int, user_id: int, allow_others: bool = False) -> Item:
        item = self.repository.get_by_id(item_id, None if allow_others else user_id)
        if not item:
            raise ServiceError("Item não encontrado")
        if not allow_others and item.user_id != user_id:
            raise ServiceError("Sem permissão para acessar este item")
        return item

    def list_user_items(self, user_id: int, page: int = 1, size: int = 10, status: Optional[ItemStatus] = ItemStatus.ACTIVE, category: Optional[str] = None) -> Tuple[List[Item], int]:
        skip = (page - 1) * size
        return self.repository.list_items(user_id=user_id, skip=skip, limit=size, status=status, category=category)

    def update_item(self, item_id: int, user_id: int, item_data: ItemUpdate) -> Item:
        item = self.get_item(item_id, user_id)
        if not item:
            raise ServiceError("Item não encontrado")
            
        if item_data.image_url:
            item_data.image_url = self._decode_image_url(item_data.image_url)
            
        updated_item = self.repository.update(item_id, user_id, item_data)
        if not updated_item:
            raise ServiceError("Falha ao atualizar o item")
        return updated_item

    def delete_item(self, item_id: int, user_id: int, permanent: bool = False) -> Dict[str, str]:
        item = self.get_item(item_id, user_id)
        if not item:
            raise ServiceError("Item não encontrado")
            
        if permanent:
            success = self.repository.hard_delete(item_id, user_id)
        else:
            success = self.repository.delete(item_id, user_id)
            
        if not success:
            raise ServiceError("Falha ao deletar o item")
        return {"message": "Item deletado com sucesso"}


    # Métodos de compatibilidade com a versão anterior
    
    def get_clothing_item(self, item_id: int, user_id: int) -> CompleteClothingItemSchema:
        """Método de compatibilidade: Obtém um item de roupa"""
        item = self.get_item(item_id, user_id)
        return self._convert_to_legacy_schema(item)

    def get_all_clothing_items(self, user_id: int) -> List[CompleteClothingItemSchema]:
        """Método de compatibilidade: Lista todos os itens de roupa"""
        items, _ = self.list_user_items(user_id, page=1, size=100)
        return [self._convert_to_legacy_schema(item) for item in items]

    def create_clothing_item(self, item: ClothingItemSchema, user_id: int) -> ClothingItemSchema:
        """Método de compatibilidade: Cria um novo item de roupa"""
        new_item_data = ItemCreate(
            name=item.name,
            description=item.description or "",
            category="roupa",  # Categoria padrão para compatibilidade
            color="não especificado",  # Cor padrão para compatibilidade
            image_url=item.image_url,
            ownership=item.ownership
        )
        created_item = self.create_item(user_id, new_item_data)
        return self._convert_to_legacy_schema(created_item)

    def update_clothing_item_status(
        self,
        item_id: int,
        user_id: int,
        status: ItemStatus
    ) -> ClothingItemSchema:
        """Método de compatibilidade: Atualiza o status de um item de roupa"""
        #status = ItemStatus.ACTIVE if item_update.status else ItemStatus.INACTIVE
        item = self.repository.update_status(item_id, user_id, status)
        if not item:
            raise ServiceError("Item não encontrado")
        return self._convert_to_legacy_schema(item)

    def delete_clothing_item(self, item_id: int, user_id: int) -> Dict[str, str]:
        """Método de compatibilidade: Remove um item de roupa"""
        return self.delete_item(item_id, user_id)

    def _convert_to_legacy_schema(self, item: Item) -> CompleteClothingItemSchema:
        """Converte um Item para o schema legado CompleteClothingItemSchema"""
        return CompleteClothingItemSchema(
            id=item.id,
            name=item.name,
            category=item.category,
            color=item.color,
            description=item.description or "",
            ownership=item.ownership,
            created_at=item.created_at,
            status=item.status.value,
            image_url=self._encode_image_url(item.image_url)
        )


    def update_item_status(self, item_id: int, user_id: int, status: ItemStatus) -> Item:
        """
        Atualiza apenas o status de um item

        Args:
            item_id: ID do item
            user_id: ID do usuário dono do item
            status: Novo status do item
            
        Returns:
            Item: Item atualizado (modelo SQLAlchemy)
            
        Raises:
            ServiceError: Se o item não for encontrado
        """
        updated_item = self.repository.update_status(item_id, user_id, status)
        if not updated_item:
            raise ServiceError("Item não encontrado")
        return updated_item