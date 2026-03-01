# Spotify Purge P0 Plan, Revised

## Summary
Build a local-first personal web app that connects to your Spotify account, lets you choose a Spotify source to sync, imports tracks from that selected source, computes a review queue on explicit refresh, and presents songs in a simple single-card review flow with `Keep`, `Delete`, `Undo`, and `Play` actions. `Delete` adds a song to a deletion queue rather than immediately removing it from Spotify. The user can switch to the queue view and confirm batch deletion via `POST /api/queue/commit_delete`.

For P0, a sync source can be:
- `Liked Songs`, treated as a special pseudo-playlist source
- any Spotify playlist available to the user

The backend stays in `/Users/kabirkapur/dev/SpotifyPurgeBackend`. The frontend should be scaffolded in the existing but currently empty sibling repo `/Users/kabirkapur/dev/SpotifyPurgeFrontend`.

## Locked Decisions
- Audience: single-user personal MVP.
- Deployment: localhost-first, but extensible for later hosted deployment.
- Database: MongoDB.
- Data access strategy: minimal compound unique keys, in-memory sorting for P0 queue generation.
- Sync model: user explicitly chooses which playlist-like source to sync; `Liked Songs` is one valid source.
- Review flow: single-card interface, no fancy animation requirements in P0.
- Deletion: queue first, then batch-confirm hard delete.
- Playback: Spotify browser playback for Premium users.
- Ranking: `50% age score + 50% recent play penalty`.
- Popularity: removed from scoring.
- Score recomputation: only when the queue is explicitly refreshed.
- Batch fetch: frontend should fetch review cards in batches of 20.
- Undo: last-action-only undo.

## Backend Architecture
Use FastAPI as the backend, but replace the current scaffolded Spotify/auth code with a proper integration layer.

Planned backend modules:
- `app/api/routes/auth.py`
- `app/api/routes/library.py`
- `app/api/routes/review.py`
- `app/api/routes/queue.py`
- `app/api/routes/playback.py`
- `app/services/spotify.py`
- `app/services/library_sync.py`
- `app/services/review_scoring.py`
- `app/services/review_batch_cache.py`
- `app/services/undo.py`
- `app/models/...`
- `app/schemas/...`

## Frontend Architecture
Use the sibling repo `/Users/kabirkapur/dev/SpotifyPurgeFrontend` for the SPA.

Recommended stack:
- React
- TypeScript
- Vite
- simple state/query layer such as React Query or a lightweight equivalent

Frontend routes:
- `/` auth gate / landing
- `/review` main review flow
- `/queue` queued deletions
- `/settings` optional minimal diagnostics/settings page

P0 UI priorities:
- correctness
- fast review loop
- clear queue state
- simple playback controls

Do not spend time on advanced motion design in P0.

## MongoDB Data Model
Use MongoDB collections rather than relational tables.

### About `id`
In MongoDB, each document has a built-in `_id`, which is the database's internal primary identifier. That is different from `spotify_track_id`, which is the business identifier from Spotify.

For this app:
- keep Mongo `_id` for all documents
- use `(user_id, spotify_track_id)` as the logical unique identity for user-track records
- do not invent extra application ids unless the document is history/event oriented

### `users`
Fields:
- `_id`
- `user_id`
- `display_name`
- `email`
- `country`
- `created_at`
- `updated_at`

### `spotify_tokens`
Fields:
- `_id`
- `user_id`
- `access_token`
- `refresh_token`
- `expires_at`
- `scope`
- `token_type`
- `created_at`
- `updated_at`

### `source_tracks`
Purpose: local cache of synced tracks plus scoring inputs for the currently supported source model.

Fields:
- `_id`
- `user_id`
- `spotify_track_id`
- `name`
- `artists`
- `album_name`
- `album_image_url`
- `duration_ms`
- `preview_url`
- `external_url`
- `spotify_added_at`
- `play_count_recent_window`
- `last_played_at_recent_window`
- `is_present_in_recent_window`
- `created_at`
- `updated_at`

Notes:
- `created_at` is when this track document was first created locally.
- `updated_at` is when it was last refreshed locally.
- `spotify_added_at` is the actual "liked at" timestamp from Spotify when the source is `Liked Songs`; for playlist sources, store the playlist-added timestamp in the same field and use it as the age input for scoring in P0.
- `play_count_recent_window` should be persisted so future refreshes can compare current recent-play evidence against prior sync state.

### `sync_sources`
Purpose: local cache of selectable Spotify sources that can be synced into the review flow.

Fields:
- `_id`
- `user_id`
- `spotify_source_id`
- `source_type` with values `liked_songs`, `playlist`
- `name`
- `owner_display_name`
- `image_url`
- `track_count`
- `is_active`
- `created_at`
- `updated_at`

Notes:
- `Liked Songs` should be represented as a synthetic source row with `source_type = liked_songs`.
- Only one source needs to be active at a time in P0.
- The active source determines which tracks are imported, reviewed, and queued.

### `track_review_state`
Fields:
- `_id`
- `user_id`
- `spotify_track_id`
- `status` with values `pending`, `kept`, `queued_for_delete`, `deleted`
- `score`
- `score_refresh_version`
- `score_components`
- `last_presented_at`
- `decision_at`
- `created_at`
- `updated_at`

Purpose:
- stores current review status
- stores score snapshot produced during the last queue refresh
- decouples review lifecycle from the raw synced-track cache

### `review_batches`
Purpose: server-side cache of precomputed review card batches.

Fields:
- `_id`
- `user_id`
- `score_refresh_version`
- `batch_number`
- `track_ids`
- `consumed_count`
- `created_at`
- `updated_at`

### `decision_history`
Purpose: enable last-action undo.

Fields:
- `_id`
- `user_id`
- `spotify_track_id`
- `previous_status`
- `new_status`
- `previous_last_presented_at`
- `previous_decision_at`
- `created_at`

### `sync_runs`
Fields:
- `_id`
- `user_id`
- `sync_type`
- `status`
- `details`
- `started_at`
- `finished_at`
- `created_at`
- `updated_at`

## MongoDB Keys and Indexes
Keep indexing minimal for P0.

Required unique indexes:
- `source_tracks`: `(user_id, spotify_track_id)`
- `track_review_state`: `(user_id, spotify_track_id)`
- `sync_sources`: `(user_id, spotify_source_id)`

Optional P0 index if queue view needs it:
- `track_review_state`: `(user_id, status)`

No score-based DB index in P0.
Reason:
- personal MVP scope
- queue ordering can be computed in memory on explicit refresh
- simpler initial schema

## Spotify Integration
### OAuth scopes
Plan for:
- `user-library-read`
- `user-library-modify`
- `playlist-read-private`
- `playlist-read-collaborative`
- `user-read-recently-played`
- `streaming`
- `user-read-email`
- `user-read-private`

### Auth flow
Use Authorization Code flow with refresh tokens.
Backend responsibilities:
- generate auth URL
- validate state
- exchange code for tokens
- persist tokens server-side
- refresh tokens automatically
- expose session-safe user info to frontend only

### Playback
Use Spotify Web Playback SDK.
Behavior:
- frontend requests playback token from backend
- browser player initializes if Premium/device constraints allow
- if playback is unavailable, review still works and UI shows clear failure state
- opening in Spotify is not the primary P0 path

## Ranking and Queue Refresh
Because Spotify does not expose true lifetime play counts or skip counts for synced tracks, P0 uses a transparent heuristic.

### Inputs
From `source_tracks`:
- `spotify_added_at`
- `play_count_recent_window`
- `last_played_at_recent_window`
- `is_present_in_recent_window`

### Score formula
- `age_score = normalized age based on spotify_added_at`
- `recent_play_penalty = normalized neglect score based on play_count_recent_window / recent-window evidence`

Final score:
- `score = 0.5 * age_score + 0.5 * recent_play_penalty`

### Important scoring rule
Scores are recomputed only when the user explicitly refreshes the queue.

That refresh should:
1. load all pending tracks for the user
2. compute scores in memory
3. update `track_review_state.score`, `score_components`, and `score_refresh_version`
4. generate fresh `review_batches`
5. invalidate any prior batch cache for that user

### Tie-breaking
When two songs have the same score:
1. older `spotify_added_at` first
2. never-presented tracks before previously presented tracks
3. older `last_presented_at` first

## Review Batch Fetching and Caching
Do not fetch one card at a time.

### Batch size
- initial batch size: `20`

### Caching model
Use server-side batch caching plus client-side in-memory cache.

#### Server-side
On queue refresh:
- backend computes the full ordered list of pending track ids
- backend slices it into batches of 20
- backend stores those batches in `review_batches` with `score_refresh_version`

#### Client-side
Frontend behavior:
- fetch current batch from backend
- keep the batch in memory on the client
- advance locally as the user makes decisions
- prefetch the next batch when the current batch falls below a threshold, recommended threshold `5`
- discard client cache when queue is refreshed

### Why this approach
- avoids calling `/next` for every swipe
- keeps review interactions instant
- maintains deterministic ordering for a given `score_refresh_version`
- keeps caching simple without requiring browser persistence in P0

### Batch API shape
Replace `GET /api/review/next` with a batched API.

Recommended endpoints:
- `POST /api/review/refresh`
- `GET /api/review/batch?batch_number=1`
- `POST /api/review/decision`
- `POST /api/review/undo`

`GET /api/review/batch` should return:
- `score_refresh_version`
- `batch_number`
- `tracks`
- `remaining_count`
- `has_more`

## Review Flow
### Review card
Display:
- album art
- track name
- artist names
- album name
- play/pause
- keep
- delete
- undo
- remaining count

No expanded metadata panel in P0.

### Actions
- `Keep`: set status to `kept`
- `Delete`: set status to `queued_for_delete`
- `Undo`: revert only the immediately previous keep/delete action

Undo behavior:
- only available for the last review action
- restores prior `track_review_state`
- restores the card to the front of the local review buffer or current session position
- does not trigger score recomputation

## Queue View
Queue page should show all tracks currently marked `queued_for_delete`.

Display:
- album art
- title
- artist
- remove-from-queue action
- total queued count
- confirm delete button

### Delete confirmation endpoint
Use:
- `POST /api/queue/commit_delete`

Not:
- `POST /api/queue/commit`

### Commit delete behavior
On confirm:
- backend sends remove-saved-tracks requests to Spotify in chunks compatible with Spotify limits
- successful removals become `deleted`
- failed removals remain `queued_for_delete`
- response includes success/failure counts and failed track ids

## API Surface
### Auth
- `GET /api/auth/login`
- `GET /api/auth/callback`
- `POST /api/auth/logout`

### Session
- `GET /api/me`

### Library
- `GET /api/library/sources`
- `POST /api/library/sync`
- `GET /api/library/status`

### Review
- `POST /api/review/refresh`
- `GET /api/review/batch`
- `POST /api/review/decision`
- `POST /api/review/undo`

### Queue
- `GET /api/queue`
- `DELETE /api/queue/{trackId}`
- `POST /api/queue/commit_delete`

### Playback
- `GET /api/playback/token`
- optional `POST /api/playback/transfer`

## API and Type Contracts
### Review batch response
```json
{
  "scoreRefreshVersion": 3,
  "batchNumber": 1,
  "remainingCount": 187,
  "hasMore": true,
  "tracks": [
    {
      "spotifyTrackId": "abc",
      "name": "Song",
      "artists": ["Artist"],
      "albumName": "Album",
      "albumImageUrl": "https://...",
      "durationMs": 123456,
      "externalUrl": "https://open.spotify.com/...",
      "score": 0.82
    }
  ]
}
```

### Decision request
```json
{
  "trackId": "spotify-track-id",
  "decision": "keep"
}
```

### Undo response
```json
{
  "restoredTrackId": "spotify-track-id",
  "restoredStatus": "pending"
}
```

### Commit delete response
```json
{
  "requested": 25,
  "deleted": 23,
  "failed": 2,
  "failedTrackIds": ["..."]
}
```

## Session and Security
For localhost P0:
- use secure random session cookies
- keep Spotify tokens server-side only
- do not expose refresh token to frontend
- validate OAuth `state`
- centralize access-token refresh in backend service
- restrict CORS to the local frontend origin

## Sync Strategy
### Initial sync
After first login:
- fetch available sync sources
- present the user with a source picker
- do nothing until the user explicitly chooses a source and starts sync
- fetch all tracks for the chosen source via pagination
- fetch recent playback history available from Spotify
- upsert `sync_sources`
- upsert `source_tracks`
- initialize `track_review_state` for unseen tracks
- compute scores synchronously
- generate `review_batches` synchronously

The initial `Sync` action is synchronous in P0. The user waits for import, review-state initialization, scoring, and batch generation to finish before entering review.

### Incremental sync
On later use:
- allow the user to choose any available source before syncing
- refresh source metadata
- refresh recent playback window
- refresh tracks for the chosen source
- reconcile removed/added tracks
- update `play_count_recent_window`, `last_played_at_recent_window`, `is_present_in_recent_window`
- do not recompute scores automatically

The queue remains based on the last explicit refresh until the user refreshes again.

## Edge Cases
Explicitly handle:
- user is not Premium: playback disabled, review still works
- playback SDK cannot initialize: review still works
- no tracks in selected source: empty state
- no pending songs left: completion state and link to queue
- expired token: transparent refresh or reconnect
- track removed directly in Spotify: reconcile on sync
- unavailable/local tracks: allow keep/delete, playback may fail
- Spotify partial failure during commit delete: leave failures queued
- duplicate decision clicks: make decision endpoint idempotent
- undo after refresh or batch boundary: only the immediately previous action is reversible

## Testing
### Backend tests
- OAuth URL generation and callback validation
- token refresh before Spotify calls
- library source listing returns playlists plus `Liked Songs`
- selected-source sync pagination and upsert behavior
- recent playback sync updates `play_count_recent_window` correctly
- queue refresh computes `50/50` scores correctly
- queue refresh writes `score_refresh_version` and server-side batches
- batched retrieval returns deterministic 20-card chunks
- decision endpoint updates status correctly
- undo endpoint restores the immediately previous decision correctly
- `commit_delete` chunks Spotify removal calls correctly and handles partial failures

### Frontend tests
- auth gate behavior
- review screen renders batched cards
- keep/delete consumes the local cached batch correctly
- undo restores the previous card correctly
- prefetch triggers when local batch falls below threshold
- queue view renders queued tracks and supports remove-from-queue
- playback control handles ready/unavailable/error states

### Caching-specific tests
These are required.
- backend returns the same ordered batch contents for a stable `score_refresh_version`
- client consumes batch locally without refetch per card
- client prefetches the next batch before depletion
- client invalidates cached batches after queue refresh
- undo works correctly when the restored card came from the current cached batch
- no duplicate cards appear when transitioning between prefetched batches

## Implementation Order
1. Replace current Spotify auth/config scaffold in backend.
2. Add MongoDB connection, collections, repository layer, and unique compound keys.
3. Implement Spotify source discovery plus source-selected sync for playlists and `Liked Songs`, along with recent play window sync.
4. Add review-state initialization and explicit queue-refresh scoring service.
5. Implement server-side review batch cache and batched review APIs.
6. Implement decision and last-action undo flow.
7. Implement queue view and `POST /api/queue/commit_delete`.
8. Scaffold frontend in `/Users/kabirkapur/dev/SpotifyPurgeFrontend` and build auth/review/queue screens.
9. Integrate Spotify Web Playback SDK.
10. Add backend, frontend, and caching-focused tests.
11. Manually validate localhost flow end to end.

## Assumptions and Defaults
- MongoDB is the P0 database.
- `Liked Songs` is treated as a special source in the same source-picker flow as playlists.
- Only one sync source is active at a time in P0.
- Queue ordering is computed in memory during explicit refresh, not via DB-sorted score queries.
- `spotify_added_at`, not local `created_at`, is the age input for scoring; for playlist sources this field stores the playlist-added timestamp used for scoring.
- `created_at` and `updated_at` are still stored on `source_tracks` for lifecycle/audit and initialization needs.
- `play_count_recent_window` is persisted on `source_tracks` to support future reconciliation and refresh comparisons.
- Score values remain fixed until the user explicitly refreshes the queue.
- Review batches are cached on both server and client, with the client cache being in-memory only for P0.
- Advanced animation work is out of scope until the base UI is solid.
