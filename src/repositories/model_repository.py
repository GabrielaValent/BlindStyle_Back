from typing import Dict, Optional
import pickle
from tensorflow.keras.models import Model, load_model
import os

class ModelRepository:
    """
    Repositório para gerenciamento do modelo de ML e encoders
    """
    
    def __init__(self, model_path: str, encoders_path: str):
        self.model_path = model_path
        self.encoders_path = encoders_path
        self._model: Optional[Model] = None
        self._encoders: Optional[Dict] = None

    async def get_model(self) -> Model:
        """
        Carrega e retorna o modelo. Implementa lazy loading para otimização de memória.
        """
        if self._model is None:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Arquivo do modelo não encontrado: {self.model_path}")
            self._model = load_model(self.model_path, safe_mode=False)
        return self._model

    async def get_encoders(self) -> Dict:
        """
        Carrega e retorna os encoders. Implementa lazy loading para otimização de memória.
        """
        if self._encoders is None:
            if not os.path.exists(self.encoders_path):
                raise FileNotFoundError(f"Arquivo de encoders não encontrado: {self.encoders_path}")
            with open(self.encoders_path, 'rb') as f:
                self._encoders = pickle.load(f)
        return self._encoders

    async def update_model(self, model_path: str) -> None:
        """
        Atualiza o modelo com um novo arquivo
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Novo arquivo do modelo não encontrado: {model_path}")
        self.model_path = model_path
        self._model = None  # Força recarregamento na próxima chamada

    async def update_encoders(self, encoders_path: str) -> None:
        """
        Atualiza os encoders com um novo arquivo
        """
        if not os.path.exists(encoders_path):
            raise FileNotFoundError(f"Novo arquivo de encoders não encontrado: {encoders_path}")
        self.encoders_path = encoders_path
        self._encoders = None  # Força recarregamento na próxima chamada

    async def get_encoder_classes(self, attribute: str) -> list:
        """
        Retorna as classes disponíveis para um determinado atributo
        """
        encoders = await self.get_encoders()
        if attribute not in encoders:
            raise KeyError(f"Atributo não encontrado nos encoders: {attribute}")
        return encoders[attribute].classes_

    async def get_output_sizes(self) -> Dict[str, int]:
        """
        Retorna o tamanho da saída para cada atributo
        """
        encoders = await self.get_encoders()
        return {key: len(encoder.classes_) for key, encoder in encoders.items()}