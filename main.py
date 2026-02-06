#!/usr/bin/env python3
"""
Create a YouTube Music playlist from an Excel or CSV file.

Examples:

  python main.py my_list.xlsx "My playlist" --songs-per-artist 5
  python main.py artists.csv "Top 2020" --artist-column Artist --min-year 2018
  python main.py songs.xlsx "Setlist" --song-column Song --song-artist-column Artist
  python main.py list.csv "Playlist" --song-artist-column "Song - Artist"
"""
import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create YouTube Music playlist from Excel/CSV"
    )
    parser.add_argument(
        "file",
        type=Path,
        help="Path to .xlsx or .csv file",
    )
    parser.add_argument(
        "playlist_title",
        type=str,
        help="Title of the playlist to create",
    )
    parser.add_argument(
        "--description",
        "-d",
        type=str,
        default="",
        help="Playlist description",
    )
    parser.add_argument(
        "--oauth",
        type=Path,
        default=Path("oauth.json"),
        help="Path to oauth.json (default: oauth.json)",
    )
    parser.add_argument(
        "--artist-column",
        "-a",
        type=str,
        default=None,
        help="Column name for artists (N songs per artist mode)",
    )
    parser.add_argument(
        "--song-column",
        "-s",
        type=str,
        default=None,
        help="Column name for song titles",
    )
    parser.add_argument(
        "--song-artist-column",
        type=str,
        default=None,
        help='Column with "Song" or "Song - Artist"',
    )
    parser.add_argument(
        "--songs-per-artist",
        "-n",
        type=int,
        default=5,
        help="In artist mode: how many songs per artist (default: 5)",
    )
    parser.add_argument(
        "--min-year",
        type=int,
        default=None,
        help="Only include songs from this year onward (e.g. 2018)",
    )
    parser.add_argument(
        "--allow-live",
        action="store_true",
        help="Include live versions (default: exclude)",
    )
    parser.add_argument(
        "--public",
        action="store_true",
        help="Create public playlist (default: private)",
    )
    args = parser.parse_args()

    from src.playlist_builder import build_playlist_from_file

    playlist_id = build_playlist_from_file(
        args.file,
        args.playlist_title,
        playlist_description=args.description,
        oauth_path=args.oauth,
        artist_column=args.artist_column,
        song_column=args.song_column,
        song_artist_column=args.song_artist_column,
        songs_per_artist=args.songs_per_artist,
        min_year=args.min_year,
        skip_live=not args.allow_live,
        privacy="PUBLIC" if args.public else "PRIVATE",
    )
    print(f"Playlist created: {args.playlist_title}")
    print(f"ID: {playlist_id}")
    print(f"Link: https://music.youtube.com/playlist?list={playlist_id}")


if __name__ == "__main__":
    main()
