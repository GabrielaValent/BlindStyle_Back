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
    description="Recebe base64 da imagem para extração de features"
)
async def extract_features_from_base64(
    request: FeatureExtractionRequest,
    current_user: User = Depends(get_current_user),
    app_service: DescriptionAppService = Depends(get_description_app_service)
):
    try:
        _ = base64.b64decode(request.image_base64)
        
        result = app_service.extract_clothing_features(request)

        if not result.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.description
            )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao processar arquivo: {str(e)}"
        )