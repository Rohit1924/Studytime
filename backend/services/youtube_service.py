"""YouTube Data API v3 client calls (uses education_filter and youtube_helpers)."""

import json

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config import YOUTUBE_API_KEY
from services.education_filter import is_educational, is_playable_title
from services.youtube_helpers import (
    build_search_query,
    clean_text,
    format_duration_label,
    parse_iso_duration,
    pick_thumbnail,
)

_youtube_client = None


class YouTubeAPIError(Exception):
    """Structured error carrying an HTTP status code for API routers."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _get_client():
    global _youtube_client
    if not YOUTUBE_API_KEY or YOUTUBE_API_KEY == "YOUR_YOUTUBE_DATA_API_V3_KEY_HERE":
        raise YouTubeAPIError(
            "YOUTUBE_API_KEY is not configured in .env file.",
            status_code=503,
        )
    if _youtube_client is None:
        _youtube_client = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
    return _youtube_client


def _map_http_error(exc: HttpError) -> YouTubeAPIError:
    status = getattr(exc.resp, "status", 502)
    try:
        payload = json.loads(exc.content.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, json.JSONDecodeError):
        payload = {}
    error = payload.get("error", {}) if isinstance(payload, dict) else {}
    message = str(error.get("message", "")) if isinstance(error, dict) else ""
    reasons = {
        str(item.get("reason", ""))
        for item in error.get("errors", [])
        if isinstance(item, dict)
    } if isinstance(error, dict) else set()
    details = f"{message} {' '.join(reasons)}".lower()

    if "quotaexceeded" in details:
        return YouTubeAPIError(
            "Daily YouTube API quota exceeded. Cached searches still work — please try again tomorrow.",
            status_code=429,
        )
    if "keyinvalid" in details or "api_key_invalid" in details or "api key not valid" in details:
        return YouTubeAPIError(
            "YouTube API key in .env is invalid or restricted.",
            status_code=403,
        )
    if status == 404 or "playlistnotfound" in details:
        return YouTubeAPIError(
            "YouTube playlist not found or is private.",
            status_code=404,
        )
    if status == 400 and message:
        return YouTubeAPIError(f"YouTube rejected the request: {message}")
    return YouTubeAPIError(f"YouTube API request failed (HTTP {status}).", status_code=502)


def get_playlist_videos(playlist_id: str, max_results: int | None = None) -> list[dict]:
    """Fetch playable videos from a YouTube playlist, optionally stopping at a limit."""
    client = _get_client()
    videos: list[dict] = []
    try:
        request = client.playlistItems().list(
            part="snippet,contentDetails",
            playlistId=playlist_id,
            maxResults=50,
        )
        while request is not None:
            response = request.execute()
            for item in response.get("items", []):
                snippet = item.get("snippet", {})
                title = clean_text(snippet.get("title", ""))
                if not is_playable_title(title):
                    continue
                video_id = (
                    item.get("contentDetails", {}).get("videoId")
                    or snippet.get("resourceId", {}).get("videoId")
                )
                if video_id:
                    videos.append({"video_id": video_id, "title": title})
                    if max_results is not None and len(videos) >= max_results:
                        return videos
            request = client.playlistItems().list_next(request, response)
        return videos
    except HttpError as exc:
        raise _map_http_error(exc) from exc


def search_study_playlists(
    query: str,
    category: str = "",
    max_results: int = 12,
) -> list[dict]:
    """Search YouTube playlists filtered by the existing educational rule."""
    client = _get_client()
    final_query = build_search_query(query, category=category, one_shot=False)
    try:
        response = (
            client.search()
            .list(
                part="snippet",
                q=final_query,
                type="playlist",
                maxResults=max_results,
                safeSearch="strict",
            )
            .execute()
        )
    except HttpError as exc:
        raise _map_http_error(exc) from exc

    results: list[dict] = []
    for item in response.get("items", []):
        playlist_id = item.get("id", {}).get("playlistId")
        if not playlist_id:
            continue
        snippet = item.get("snippet", {})
        title = clean_text(snippet.get("title", ""))
        description = clean_text(snippet.get("description", ""))
        if not is_educational(title, description):
            continue
        results.append(
            {
                "playlist_id": playlist_id,
                "title": title,
                "description": description,
                "channel_title": (snippet.get("channelTitle") or "Unknown channel").strip(),
                "thumbnail": pick_thumbnail(snippet),
                "url": f"https://www.youtube.com/playlist?list={playlist_id}",
            }
        )
    return results


def fetch_video_durations(video_ids: list[str]) -> dict[str, int]:
    """Batch fetch exact video durations (1 quota unit per 50 videos)."""
    if not video_ids:
        return {}
    client = _get_client()
    durations: dict[str, int] = {}
    for start in range(0, len(video_ids), 50):
        batch = video_ids[start : start + 50]
        try:
            response = (
                client.videos()
                .list(part="contentDetails", id=",".join(batch))
                .execute()
            )
        except HttpError as exc:
            raise _map_http_error(exc) from exc
        for item in response.get("items", []):
            vid = item.get("id")
            if vid:
                durations[vid] = parse_iso_duration(
                    item.get("contentDetails", {}).get("duration", "")
                )
    return durations


def search_oneshot_videos(
    query: str,
    category: str = "",
    max_results: int = 12,
) -> list[dict]:
    """Search long-form (20+ min) embeddable educational one-shot videos."""
    client = _get_client()
    final_query = build_search_query(query, category=category, one_shot=True)
    try:
        response = (
            client.search()
            .list(
                part="snippet",
                q=final_query,
                type="video",
                videoDuration="long",
                videoEmbeddable="true",
                safeSearch="strict",
                maxResults=max_results,
            )
            .execute()
        )
    except HttpError as exc:
        raise _map_http_error(exc) from exc

    candidates: list[dict] = []
    video_ids: list[str] = []
    for item in response.get("items", []):
        video_id = item.get("id", {}).get("videoId")
        if not video_id:
            continue
        snippet = item.get("snippet", {})
        if snippet.get("liveBroadcastContent", "none") != "none":
            continue
        title = clean_text(snippet.get("title", ""))
        description = clean_text(snippet.get("description", ""))
        if not is_educational(title, description):
            continue
        video_ids.append(video_id)
        candidates.append(
            {
                "video_id": video_id,
                "title": title,
                "description": description,
                "channel_title": (snippet.get("channelTitle") or "Unknown channel").strip(),
                "thumbnail": pick_thumbnail(snippet),
                "url": f"https://www.youtube.com/watch?v={video_id}",
            }
        )

    durations = fetch_video_durations(video_ids)
    for item in candidates:
        seconds = durations.get(item["video_id"], 0)
        item["duration_seconds"] = seconds
        item["duration_label"] = format_duration_label(seconds) if seconds else ""
    return candidates
