from fastapi import APIRouter

from app.api.v1.endpoints.assistant import router as assistant_router
from app.api.v1.endpoints.admin import router as admin_router
from app.api.v1.endpoints.dashboard import router as dashboard_router
from app.api.v1.endpoints.graph import router as graph_router
from app.api.v1.endpoints.impact import router as impact_router
from app.api.v1.endpoints.ingestion import router as ingestion_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.notifications import router as notifications_router
from app.api.v1.endpoints.search import router as search_router
from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.workspaces import router as workspaces_router
from app.auth.router import router as auth_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(workspaces_router)
api_v1_router.include_router(dashboard_router)
api_v1_router.include_router(users_router)
api_v1_router.include_router(notifications_router)
api_v1_router.include_router(search_router)
api_v1_router.include_router(graph_router)
api_v1_router.include_router(assistant_router)
api_v1_router.include_router(impact_router)
api_v1_router.include_router(ingestion_router)
api_v1_router.include_router(admin_router)
