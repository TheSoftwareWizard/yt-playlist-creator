"""YouTube Music client: search, create playlist, add tracks."""
from pathlib import Path

from ytmusicapi import YTMusic


def get_client(oauth_path: str | Path = "oauth.json") -> YTMusic:
    """Initialize YTMusic with OAuth file. Run `ytmusicapi oauth` first."""
    path = Path(oauth_path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run: ytmusicapi oauth")
    return YTMusic(str(path))


def search_song(
    yt: YTMusic,
    query: str,
    *,
    filter_type: str = "songs",
    limit: int = 5,
    min_year: int | None = None,
    skip_live: bool = True,
) -> list[dict]:
    """
    Search for songs and return results with videoId.

    Returns:
        List of dicts with 'videoId', 'title', 'artists', 'year' (if available).
    """
    results = yt.search(query, filter=filter_type, limit=limit)
    out = []
    for r in results:
        if "videoId" not in r:
            continue
        title = (r.get("title") or "").lower()
        if skip_live and any(
            x in title for x in ("live)", "(live", "en vivo", "acoustic live")
        ):
            continue
        year = None
        if "year" in r:
            try:
                year = int(r["year"])
            except (TypeError, ValueError):
                pass
        if min_year is not None and year is not None and year < min_year:
            continue
        out.append({
            "videoId": r["videoId"],
            "title": r.get("title", ""),
            "artists": r.get("artists", []),
            "year": year,
        })
    return out


def create_playlist(
    yt: YTMusic,
    title: str,
    description: str = "",
    *,
    privacy: str = "PRIVATE",
    video_ids: list[str] | None = None,
) -> str:
    """Create a playlist, optionally with initial video_ids. Returns playlistId."""
    result = yt.create_playlist(
        title=title,
        description=description,
        privacy_status=privacy,
        video_ids=video_ids or None,
    )
    if isinstance(result, dict):
        raise RuntimeError(f"Error creating playlist: {result}")
    return result


def add_to_playlist(
    yt: YTMusic,
    playlist_id: str,
    video_ids: list[str],
    *,
    duplicates: bool = False,
) -> str | dict:
    """Add videoIds to an existing playlist."""
    return yt.add_playlist_items(
        playlist_id,
        videoIds=video_ids,
        duplicates=duplicates,
    )
