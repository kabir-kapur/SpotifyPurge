from fastapi import APIRouter, status

from app.schemas.meta import FeatureStatus

router = APIRouter(prefix="/review", tags=["review"])


@router.post(
    "/refresh",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def refresh_review_queue() -> FeatureStatus:
    return FeatureStatus(
        feature="review-refresh",
        detail="Review queue refresh is not implemented yet.",
    )


@router.get(
    "/batch",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def get_review_batch() -> FeatureStatus:
    return FeatureStatus(
        feature="review-batch",
        detail="Review batch retrieval is not implemented yet.",
    )


@router.post(
    "/decision",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def submit_review_decision() -> FeatureStatus:
    return FeatureStatus(
        feature="review-decision",
        detail="Review decision submission is not implemented yet.",
    )


@router.post(
    "/undo",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def undo_decision() -> FeatureStatus:
    return FeatureStatus(
        feature="undo-review",
        detail="Decision undo is not implemented yet.",
    )
