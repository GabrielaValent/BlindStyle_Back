import base64
import tempfile
from pathlib import Path
from PIL import Image
import io

from src.schemas.description import ClothingFeatures, FeatureExtractionResponse

from modules import FeatureExtractor

class AIService:
    def __init__(self):
        #TODO inject properly
        self.extractor = FeatureExtractor()
        
    #TODO MOVE to utils AND REFRACTOR
    def generate_description_from_features(self, features: dict) -> str:
        parts = []

        if category := features.get("category"):
                parts.append(f"Um {category}")

        if item_type := features.get("item_type"):
                parts.append(f"do tipo {item_type}")

        if color := features.get("primary_color"):
                parts.append(f"de cor {color}")

        if texture := features.get("texture"):
                parts.append(f"com textura {texture}")

        if print_category := features.get("print_category"):
                parts.append(f"estampa {print_category}")

        if usage := features.get("usage"):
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
            
            #TODO MOVE ALL LOGIC FOR FILE TO ITS OWN SERVICE DELETE TEMP FOLDER AND FILE AFTER 
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                image_path = temp_path / "temp_image.jpg"
                
                image = Image.open(io.BytesIO(image_data))
                image.save(image_path, format='JPEG')
                print("salvo")
                #TODO USE img preprocess
                result = self.extractor.extract_features_in_memory(temp_path)
                
                if not result:
                    return FeatureExtractionResponse(
                        success=False,
                        description="Falha ao extrair features da imagem"
                    )
                
                first_key = list(result.keys())[0]
                features_data = result[first_key]
                
                if "error" in features_data:
                    return FeatureExtractionResponse(
                        success=False,
                        description=features_data.get("error"),
                    )
                
                features = ClothingFeatures(**features_data)
                
                return FeatureExtractionResponse(
                    success=True,
                    features = features,
                    description = self.generate_description_from_features(features.model_dump()) 
                )
                
        except Exception as e:
            return FeatureExtractionResponse(
                success=False,
                description=f"Erro ao processar imagem: {str(e)}"
            )
