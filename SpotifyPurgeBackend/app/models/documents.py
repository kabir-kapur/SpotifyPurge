from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(UTC)


class MongoDocument(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class UserDocument(MongoDocument):
    user_id: str
    display_name: str | None = None
    email: str | None = None
    country: str | None = None


class SpotifyTokenDocument(MongoDocument):
    user_id: str
    access_token: str
    refresh_token: str
    expires_at: datetime
    scope: list[str]
    token_type: str = "Bearer"


class LikedTrackDocument(MongoDocument):
    user_id: str
    spotify_track_id: str
    name: str
    artists: list[str]
    album_name: str
    album_image_url: str | None = None
    duration_ms: int
    preview_url: str | None = None
    external_url: str
    spotify_added_at: datetime
    play_count_recent_window: int = 0
    last_played_at_recent_window: datetime | None = None
    is_present_in_recent_window: bool = False


class TrackReviewStateDocument(MongoDocument):
    user_id: str
    spotify_track_id: str
    status: Literal["pending", "kept", "queued_for_delete", "deleted"] = "pending"
    score: float | None = None
    score_refresh_version: int | None = None
    score_components: dict[str, Any] = Field(default_factory=dict)
    last_presented_at: datetime | None = None
    decision_at: datetime | None = None


class ReviewBatchDocument(MongoDocument):
    user_id: str
    score_refresh_version: int
    batch_number: int
    track_ids: list[str]
    consumed_count: int = 0


class DecisionHistoryDocument(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    user_id: str
    spotify_track_id: str
    previous_status: Literal["pending", "kept", "queued_for_delete", "deleted"]
    new_status: Literal["pending", "kept", "queued_for_delete", "deleted"]
    previous_last_presented_at: datetime | None = None
    previous_decision_at: datetime | None = None
    created_at: datetime = Field(default_factory=utc_now)


class SyncRunDocument(MongoDocument):
    user_id: str
    sync_type: str
    status: Literal["pending", "running", "succeeded", "failed"] = "pending"
    details: dict[str, Any] = Field(default_factory=dict)
    started_at: datetime | None = None
    finished_at: datetime | None = None
