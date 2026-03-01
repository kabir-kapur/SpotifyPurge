from fastapi import APIRouter, status

from app.schemas.meta import FeatureStatus

router = APIRouter(tags=["auth"])


@router.get(
    "/me",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def get_me() -> FeatureStatus:
    return FeatureStatus(
        feature="session-me",
        detail="Session lookup is not implemented yet.",
    )


@router.get(
    "/auth/login",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def login() -> FeatureStatus:
    return FeatureStatus(
        feature="auth-login",
        detail="Spotify OAuth login is not implemented yet.",
    )


@router.get(
    "/auth/callback",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def callback() -> FeatureStatus:
    return FeatureStatus(
        feature="auth-callback",
        detail="Spotify OAuth callback handling is not implemented yet.",
    )


@router.post(
    "/auth/logout",
    response_model=FeatureStatus,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
)
def logout() -> FeatureStatus:
    return FeatureStatus(
        feature="auth-logout",
        detail="Logout is not implemented yet.",
    )
