from fastapi import APIRouter

from app.api.routes.auth import router as auth_router
from app.api.routes.library import router as library_router
from app.api.routes.playback import router as playback_router
from app.api.routes.queue import router as queue_router
from app.api.routes.review import router as review_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(library_router)
api_router.include_router(review_router)
api_router.include_router(queue_router)
api_router.include_router(playback_router)
