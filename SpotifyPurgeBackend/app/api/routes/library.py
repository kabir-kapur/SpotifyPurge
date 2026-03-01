from fastapi import APIRouter, status

from app.schemas.meta import FeatureStatus

router = APIRouter(prefix="/library", tags=["library"])


@router.get(
    "/status",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def get_library_status() -> FeatureStatus:
    return FeatureStatus(
        feature="library-status",
        detail="Library status is not implemented yet.",
    )


@router.post(
    "/sync",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def sync_library() -> FeatureStatus:
    return FeatureStatus(
        feature="library-sync",
        detail="Liked-song sync is not implemented yet.",
    )

    
