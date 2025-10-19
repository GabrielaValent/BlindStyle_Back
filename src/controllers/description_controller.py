import base64
from fastapi import APIRouter, HTTPException, Depends,status, UploadFile, File
from dependency_injector.wiring import inject, Provider

from src.core.dependencies import get_current_user
from src.schemas.description import DescriptionRequestSchema, DescriptionReturnSchema
from src.app_services.description_app_service import DescriptionAppService

from src.app_services.description_app_service import DescriptionAppService
from src.schemas.description import (
  FeatureExtractionRequest,
  FeatureExtractionResponse
)
from src.core.dependencies import get_current_user, get_description_app_service
from src.models.user import User

router = APIRouter(
    prefix="/api/descriptions",
    tags=["descriptions"]
)

@router.post(
  "/extract-features/upload", 
  response_model=FeatureExtractionResponse,
  summary="Extrai features via upload de arquivo",
  description="Upload direto de imagem para extração de features"
)
async def extract_features_from_upload(file: UploadFile = File(..., description="Imagem da peça de roupa (JPG/PNG)"), current_user: User = Depends(get_current_user), app_service: DescriptionAppService = Depends(get_description_app_service)):
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Arquivo deve ser uma imagem (JPG, PNG)"
        )
    
    try:
        contents = await file.read()
        image_base64 = base64.b64encode(contents).decode('utf-8')
        request = FeatureExtractionRequest(image_base64=image_base64)
        result = app_service.extract_clothing_features(request)
        
        if not result.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.error
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao processar arquivo: {str(e)}"
        )