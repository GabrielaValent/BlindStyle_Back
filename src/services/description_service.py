import numpy as np
from typing import Dict, List, Tuple

from src.repositories.model_repository import ModelRepository

class DescriptionService:
    def __init__(self, model_repository: ModelRepository):
        self.model_repository = model_repository

    async def get_output_sizes(self) -> Dict[str, int]:
        """
        Obtém os tamanhos de saída para cada atributo
        """
        return await self.model_repository.get_output_sizes()

    async def decode_prediction(self, attribute: str, pred_probs: np.ndarray) -> Tuple[str, float]:
        """
        Decodifica a predição para um atributo específico
        """
        encoders = await self.model_repository.get_encoders()
        label = encoders[attribute].classes_[np.argmax(pred_probs)]
        confidence = np.max(pred_probs)
        return label, confidence

    async def predict(self, image: np.ndarray) -> Dict[str, List[str]]:
        """
        Realiza a predição na imagem
        """
        model = await self.model_repository.get_model()
        predictions = model.predict(image)
        
        decoded_predictions = {
            "gender_output": [],
            "gender_confidence": [],
            "subCategory_output": [],
            "subCategory_confidence": [],
            "articleType_output": [],
            "articleType_confidence": [],
            "baseColour_output": [],
            "baseColour_confidence": [],
            "usage_output": [],
            "usage_confidence": []
        }

        output_sizes = await self.get_output_sizes()
        for i, attribute in enumerate(output_sizes.keys()):
            pred_probabilities = predictions[i]
            label, confidence = await self.decode_prediction(attribute, pred_probabilities)
            
            decoded_predictions[f"{attribute}_output"].append(str(label))
            decoded_predictions[f"{attribute}_confidence"].append(str(confidence))
        
        return decoded_predictions

    async def format_predictions(self, predictions: Dict[str, List[str]]) -> Dict:
        """
        Formata as predições em um formato amigável
        """
        certain = []
        incertain = []
        
        for field in predictions:
            if '_output' in field:
                output_value = predictions[field][0]
                confidence_key = field.replace('_output', '_confidence')
                confidence_value = float(predictions[confidence_key][0])
                
                if confidence_value >= 0.6:
                    certain.append(output_value.lower())
                else:
                    incertain.append(output_value.lower())
        
        description_parts = []
        if certain:
            description_parts.append(f"This clothing article is {', '.join(certain)}.")
        if incertain:
            description_parts.append(f"It's also probably {', '.join(incertain)}, but I'm not sure.")
            description_parts.append("If you want more precise descriptions, try sending a different photo.")
        
        description = " ".join(description_parts)
        
        return {
            "predictions": [{
                "description": description,
                "certain": certain,
                "incertain": incertain
            }]
        }