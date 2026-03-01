# SpotifyPurgeBackend

FastAPI backend for the Spotify Purge MVP.

## Milestone 1 status

The backend is aligned to the P0 architecture skeleton in `../PLAN.md`:
- MongoDB-first configuration surface
- planned route modules under `app/api/routes`
- planned service modules under `app/services`
- shared schema and model modules for later implementation slices

This milestone intentionally does not implement Spotify auth, sync, scoring, or deletion behavior yet. It establishes the module layout and safe config boundaries for those features.
