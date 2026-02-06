"""Load input, search YT Music, create playlist and add tracks."""
from pathlib import Path

from .input_loader import load_artists_or_songs
from .ytmusic_client import (
    add_to_playlist,
    create_playlist,
    get_client,
    search_song,
)


def build_playlist_from_file(
    file_path: str | Path,
    playlist_title: str,
    *,
    playlist_description: str = "",
    oauth_path: str | Path = "oauth.json",
    artist_column: str | None = None,
    song_column: str | None = None,
    song_artist_column: str | None = None,
    songs_per_artist: int = 5,
    min_year: int | None = None,
    skip_live: bool = True,
    privacy: str = "PRIVATE",
) -> str:
    """
    Read Excel/CSV, search YouTube Music, create playlist and add tracks.

    Artist mode: artist_column or first column; fetches first songs_per_artist per artist.
    Song mode: song_column / song_artist_column; one search per row, first result used.

    Returns:
        playlistId of the created playlist.
    """
    entries = load_artists_or_songs(
        file_path,
        artist_column=artist_column,
        song_column=song_column,
        song_artist_column=song_artist_column,
    )
    if not entries:
        raise ValueError("No entries found in file.")

    yt = get_client(oauth_path)
    video_ids = []
    seen = set()

    for entry in entries:
        if "artist" in entry and "song" not in entry:
            query = entry["artist"]
            results = search_song(
                yt,
                query,
                limit=songs_per_artist,
                min_year=min_year,
                skip_live=skip_live,
            )
        else:
            song = entry["song"]
            artist = entry.get("artist")
            query = f"{artist} {song}" if artist else song
            results = search_song(
                yt,
                query,
                limit=1,
                min_year=min_year,
                skip_live=skip_live,
            )

        for r in results:
            vid = r["videoId"]
            if vid not in seen:
                seen.add(vid)
                video_ids.append(vid)

    if not video_ids:
        raise ValueError("No songs found on YouTube Music.")

    playlist_id = create_playlist(
        yt,
        playlist_title,
        description=playlist_description,
        privacy=privacy,
    )
    batch_size = 50
    for i in range(0, len(video_ids), batch_size):
        batch = video_ids[i : i + batch_size]
        add_to_playlist(yt, playlist_id, batch, duplicates=False)

    return playlist_id
