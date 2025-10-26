# from src.schemas.description import DescriptionRequestSchema, DescriptionReturnSchema
# from src.services.description_service import DescriptionService
# from src.services.image_service import ImageService

# class DescriptionAppService:
#     def __init__(
#         self,
#         description_service: DescriptionService,
#         image_service: ImageService
#     ):
#         self.description_service = description_service
#         self.image_service = image_service
    
#     async def process_description(self, request: DescriptionRequestSchema) -> DescriptionReturnSchema:
#         # Processa a imagem
#         preprocessed_image = await self.image_service.preprocess_image(request.input)
#         resized_image = await self.image_service.resize_image(preprocessed_image, (180, 180))
        
#         # Obtém as predições
#         predictions = await self.description_service.predict(resized_image)
        
#         # Formata as predições
#         return await self.description_service.format_predictions(predictions)



from typing import Optional
from src.services.description_service import DescriptionService
from src.services.image_service import ImageService
from src.services.ai_service import AIService
from src.schemas.description import (
  FeatureExtractionRequest, 
  FeatureExtractionResponse
)

class DescriptionAppService:
    def __init__(self, description_service: DescriptionService, image_service: ImageService, gemini_service: AIService):
        self.description_service = description_service
        self.image_service = image_service
        self.gemini_service = gemini_service
    
    def extract_clothing_features(self, request: FeatureExtractionRequest) -> FeatureExtractionResponse:
        if not request.image_base64:
            return FeatureExtractionResponse(
                success=False,
                description="Forneça image_base64 ou image_url"
            )

        return self.gemini_service.extract_features_from_base64(
            request.image_base64
        )