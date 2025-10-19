import base64
import tempfile
from pathlib import Path
from typing import Dict, Any
from PIL import Image
import io

from src.schemas.description import ClothingFeatures, FeatureExtractionResponse

from modules.feature_extractor import FeatureExtractor

class AIService:
    def __init__(self):
        self.extractor = FeatureExtractor()
        
        
    def generate_description_from_features(self, features: dict) -> str:
        parts = []

        if category := features.get("category"):
            if category.lower() != "others":
                parts.append(f"um {category}")

        if item_type := features.get("item_type"):
            if item_type.lower() != "others":
                parts.append(f"do tipo {item_type}")

        if color := features.get("primary_color"):
            if color.lower() != "others":
                parts.append(f"de cor {color}")

        if texture := features.get("texture"):
            if texture.lower() != "others":
                parts.append(f"com textura {texture}")

        if print_category := features.get("print_category"):
            if print_category.lower() != "others":
                parts.append(f"estampa {print_category}")

        if usage := features.get("usage"):
            if usage.lower() != "others":
                parts.append(f"e recomendado para uso de {usage}")

        if not parts:
            return "Nenhuma informação disponível sobre o item."

        if len(parts) > 1 and parts[-1].startswith("e "):
            return ", ".join(parts[:-1]) + ", " + parts[-1]
        else:
            return ", ".join(parts)
        
        
    
    def extract_features_from_base64(self, image_base64: str) -> FeatureExtractionResponse:
        try:
            image_data = base64.b64decode(image_base64)
            
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                image_path = temp_path / "temp_image.jpg"
                
                image = Image.open(io.BytesIO(image_data))
                image.save(image_path, format='JPEG')
                
                result = self.extractor.extract_features(temp_path)
                
                if not result:
                    return FeatureExtractionResponse(

                        description="Falha ao extrair features da imagem"
                    )
                
                first_key = list(result.keys())[0]
                features_data = result[first_key]
                
                if "error" in features_data:
                    return FeatureExtractionResponse(
                        description=features_data.get("error"),

                    )
                
                features = ClothingFeatures(**features_data)
                
                return FeatureExtractionResponse(
                    features = str(features),
                    description = self.generate_description_from_features(features.dict()) 
                )
                
        except Exception as e:
            return FeatureExtractionResponse(
                success=False,
                desription=f"Erro ao processar imagem: {str(e)}"
            )
    

        
        
        
        
        
        
        
    # def extract_features_from_url(self, image_url: str) -> FeatureExtractionResponse:
    #     """
    #     Extrai features de uma imagem via URL
        
    #     Args:
    #         image_url: URL da imagem
            
    #     Returns:
    #         FeatureExtractionResponse: Features extraídas ou erro
    #     """
    #     try:
    #         # Baixa a imagem
    #         response = requests.get(image_url, timeout=30)
    #         response.raise_for_status()
            
    #         # Converte para base64
    #         image_base64 = base64.b64encode(response.content).decode('utf-8')
            
    #         # Reutiliza o método base64
    #         return self.extract_features_from_base64(image_base64)
            
    #     except requests.RequestException as e:
    #         return FeatureExtractionResponse(
    #             success=False,
    #             error=f"Erro ao baixar imagem: {str(e)}"
    #         )
    #     except Exception as e:
    #         return FeatureExtractionResponse(
    #             success=False,
    #             error=f"Erro inesperado: {str(e)}"
    #         )
    
    def extract_features_from_folder(self, folder_path: str) -> Dict[str, Any]:
        return self.extractor.extract_features(folder_path)
    
    def process_all_folders(self) -> None:
        self.extractor.process_all_folders()