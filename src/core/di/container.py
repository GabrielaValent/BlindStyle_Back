from dependency_injector import containers, providers

from src.services.ai_service import GeminiService
from src.core.config.settings import settings

from src.repositories.model_repository import ModelRepository
from src.repositories.user_repository import UserRepository
from src.repositories.item_repository import ItemRepository
from src.repositories.suggestion_repository import SuggestionRepository

from src.services.description_service import DescriptionService
from src.services.item_service import ItemService
from src.services.suggestion_service import SuggestionService
from src.services.user_service import UserService
from src.services.oauth_service import OAuthService
from src.services.auth_service import AuthService
from src.services.image_service import ImageService

from src.app_services.description_app_service import DescriptionAppService
from src.app_services.user_app_service import UserAppService
from src.app_services.item_app_service import ItemAppService
from src.app_services.suggestion_app_service import SuggestionAppService

class Container(containers.DeclarativeContainer):

    wiring_config = containers.WiringConfiguration(modules=[])
    config = providers.Configuration()

    # ---------------- Repositórios ----------------
    user_repository = providers.Factory(UserRepository, db=providers.Dependency())
    item_repository = providers.Factory(ItemRepository, db=providers.Dependency())
    
    suggestion_repository = providers.Factory(SuggestionRepository, db=providers.Dependency())
    model_repository = providers.Singleton(ModelRepository, model_path="app/model.keras", encoders_path="app/encoders.pkl")

    # ---------------- Services ----------------
    user_service = providers.Factory(UserService, user_repository=user_repository)
    item_service = providers.Factory(ItemService, item_repository=item_repository)
    
    auth_service = providers.Factory(AuthService, user_repository=user_repository)
    oauth_service = providers.Factory(OAuthService, user_repository=user_repository)
    suggestion_service = providers.Factory(SuggestionService, suggestion_repository=suggestion_repository, item_repository=item_repository)
    gemini_service = providers.Singleton(GeminiService)
    description_service = providers.Factory(DescriptionService, model_repository=model_repository)
    image_service = providers.Factory(ImageService)

    # ---------------- App Services ----------------
    user_app_service = providers.Factory(UserAppService, user_service=user_service, auth_service=auth_service)
    item_app_service = providers.Factory(ItemAppService, item_service=item_service)
    
    description_app_service = providers.Factory(DescriptionAppService, description_service=description_service, image_service=image_service, gemini_service=gemini_service)
    suggestion_app_service = providers.Factory(SuggestionAppService, suggestion_service=suggestion_service)