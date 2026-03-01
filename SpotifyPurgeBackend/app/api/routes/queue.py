from fastapi import APIRouter, status

from app.schemas.meta import FeatureStatus

router = APIRouter(prefix="/queue", tags=["queue"])


@router.get(
    "",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def get_queue() -> FeatureStatus:
    return FeatureStatus(
        feature="queue-list",
        detail="Deletion queue retrieval is not implemented yet.",
    )


@router.delete(
    "/{trackId}",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def delete_queue_item(trackId: str) -> FeatureStatus:
    return FeatureStatus(
        feature="queue-delete-item",
        detail="Removing a single item from the queue is not implemented yet.",
    )


@router.post(
    "/commit_delete",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def commit_delete_queue() -> FeatureStatus:
    return FeatureStatus(
        feature="queue-commit-delete",
        detail="Batch delete confirmation is not implemented yet.",
    )
