from fastapi import APIRouter, status

from app.schemas.meta import FeatureStatus

router = APIRouter(prefix="/playback", tags=["playback"])


@router.get(
    "/token",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def get_playback_token() -> FeatureStatus:
    return FeatureStatus(
        feature="playback-token",
        detail="Playback token retrieval is not implemented yet.",
    )
