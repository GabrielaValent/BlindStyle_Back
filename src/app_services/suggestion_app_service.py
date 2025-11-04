import base64
import json
from pathlib import Path
from typing import List
from sqlalchemy.orm import Session

from src.schemas.sugestion import SugestionResponse, OutfitDisplay, Pieces
from src.repositories.suggestion_repository import SuggestionRepository
from modules.vector_db import VectorDB
from modules.model_input import ModelInputBuilder
from modules.pytorch_model import get_model_predictor

class SuggestionAppService:
    def __init__(self, db: Session):
        self.db = db
        self.suggestion_repository = SuggestionRepository(db)

    async def generate_suggestion(self, item_id: int, user_id: int) -> SugestionResponse:
        

        vector_db = VectorDB()
        collection_name = f"user_{str(user_id)}_pieces"

        embedding_data = vector_db.get_by_id(collection_name, str(item_id))
        if embedding_data is None:
            raise ValueError(f"Embedding not found for item_id {item_id} in user's collection {collection_name}")
        embedding = embedding_data["embedding"]

        # TODO O FILTRO WHERE TEM QUE SER PASSAD POSTERIORMENTE GARANTINDO VIA FILTERED JSON QUE A CATEGORIA É A MESMA 
        similar_results = vector_db.search_similar("pieces", embedding, n_results=10)
        similar_ids = similar_results['ids'][0]
        
        unique_outfits = set()
        for sid in similar_ids:
            outfit_id = sid.split('/')[0]
            unique_outfits.add(outfit_id)
        
        outfits_dict = {}
        for outfit_id in unique_outfits:
            pieces = vector_db.get_pieces_by_outfit("pieces", outfit_id)
            outfits_dict[outfit_id] = pieces
        
        # FASE 3: Remover do dicionário de outfits as peças similares que vieram da busca
        # Mantemos apenas as peças complementares do outfit original
        similar_piece_ids = set(similar_ids)
        
        for outfit_id in outfits_dict.keys():
            # Filtra peças, removendo as que estão nos resultados de similaridade
            original_pieces = outfits_dict[outfit_id]
            filtered_pieces = [
                piece for piece in original_pieces 
                if piece['piece_id'] not in similar_piece_ids
            ]
            outfits_dict[outfit_id] = filtered_pieces
        
        # FASE 4: Montar inputs para o modelo para cada outfit
        model_input_builder = ModelInputBuilder(max_items=5, embedding_dim=96)
        
        # Gera inputs em batch para todos os outfits
        batch_inputs = model_input_builder.build_batch_inputs(
            new_piece_embedding=embedding,
            outfits_dict=outfits_dict
        )

        # FASE 5: Carregar modelo de predição
        # Path relativo: backend/modules/../checkpoints/best_model.pth
        model_predictor = get_model_predictor(checkpoint_path="../checkpoints/best_model.pth")

        # FASE 6: Avaliar cada outfit com o modelo e filtrar top 3
        # Predição em batch para todos os outfits
        all_scores = model_predictor.predict_batch(batch_inputs)
        
        # Filtra top 3 outfits com score >= 0.8
        top_3_outfits = model_predictor.get_top_k_outfits(
            scores=all_scores,
            k=3,
            min_threshold=0.5
        )

        # FASE 7: Persistir sugestão no banco de dados
        # Converte top 3 outfits para formato CSV com paths das imagens
        outfit_csvs = []
        for outfit_id, score in top_3_outfits.items():
            # Busca as peças do outfit (sem a nova peça adicionada)
            outfit_pieces = outfits_dict.get(outfit_id, [])
            
            # Gera CSV com paths: archive\images\outfit_id\piece_name
            piece_paths = [
                f"archive\\images\\{outfit_id}\\{piece['piece_id'].split('/')[-1]}"
                for piece in outfit_pieces
            ]
            outfit_csvs.append(",".join(piece_paths))
        
        # Preenche com None se não houver 3 sugestões
        while len(outfit_csvs) < 3:
            outfit_csvs.append(None)
        
        # Verifica se já existe uma sugestão para este usuário e item, e deleta se existir
        existing_suggestion = self.suggestion_repository.get_by_user_and_item(user_id, item_id)
        if existing_suggestion:
            self.suggestion_repository.delete(existing_suggestion.id)
        
        # Salva no banco
        suggestion_record = self.suggestion_repository.create(
            user_id=user_id,
            item_id=item_id,
            outfit1=outfit_csvs[0],
            outfit2=outfit_csvs[1],
            outfit3=outfit_csvs[2]
        )

        # FASE 8: Montar SuggestionResponse com base64 e descrições
        outfits_display = []
        
        for outfit_id, score in top_3_outfits.items():
            # Carrega features do outfit do arquivo filtered_outfits
            outfit_features_path = Path(f"../filtered_outfits/{outfit_id}.json")
            
            if not outfit_features_path.exists():
                continue
                
            with open(outfit_features_path, "r") as f:
                outfit_features = json.load(f)
            
            # Busca peças do outfit
            outfit_pieces = outfits_dict.get(outfit_id, [])
            pieces_list: List[Pieces] = []
            
            for piece in outfit_pieces:
                piece_name = piece['piece_id'].split('/')[-1]
                image_path = Path(f"../archive/images/{outfit_id}/{piece_name}")
                
                # Converte imagem para base64
                image_base64 = ""
                if image_path.exists():
                    with open(image_path, "rb") as img_file:
                        image_base64 = base64.b64encode(img_file.read()).decode('utf-8')
                
                # Gera descrição a partir das features
                piece_features = outfit_features.get(f"{piece_name}", {})
                description = self._generate_description_from_features(piece_features)
                
                pieces_list.append(Pieces(
                    piece_id=piece['piece_id'],
                    image_base64=image_base64,
                    description=description
                ))
            
            outfits_display.append(OutfitDisplay(outfit_id=outfit_id, pieces=pieces_list, probability=score))
        
        # Preenche com None se não houver 3 sugestões
        while len(outfits_display) < 3:
            outfits_display.append(None)
        
        return SugestionResponse(
            Outfit1=outfits_display[0],
            Outfit2=outfits_display[1],
            Outfit3=outfits_display[2]
        )
    
    def _generate_description_from_features(self, features: dict) -> str:
        """
        Gera descrição textual a partir das features da peça
        
        Args:
            features: Dicionário com category, item_type, primary_color, usage, texture, print_category
            
        Returns:
            str: Descrição textual da peça
        """
        if not features:
            return "Item de vestuário"
        
        parts = []
        
        # Cor e tipo
        color = features.get("primary_color", "")
        item_type = features.get("item_type", "")
        
        if color and item_type:
            parts.append(f"{color} {item_type}")
        elif item_type:
            parts.append(item_type)
        
        # Textura
        texture = features.get("texture", "")
        if texture and texture != "plain":
            parts.append(f"de {texture}")
        
        # Categoria de estampa
        print_cat = features.get("print_category", "")
        if print_cat and print_cat != "plain":
            parts.append(f"com estampa {print_cat}")
        
        # Uso
        usage = features.get("usage", "")
        if usage:
            parts.append(f"para uso {usage}")
        
        description = " ".join(parts) if parts else "Item de vestuário"
        
        # Capitaliza primeira letra
        return description[0].upper() + description[1:] if description else "Item"
