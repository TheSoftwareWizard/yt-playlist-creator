"""Load artists or songs from Excel (.xlsx) or CSV."""
from pathlib import Path

import pandas as pd


def load_artists_or_songs(
    path: str | Path,
    *,
    artist_column: str | None = None,
    song_column: str | None = None,
    song_artist_column: str | None = None,
) -> list[dict]:
    """
    Read an Excel or CSV file and return a list of entries to search.

    Artist mode: one row per artist. Song mode: one row per "song" or "song - artist".

    Returns:
        List of dicts with 'artist', and optionally 'song'. Artist mode has only 'artist'.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        df = pd.read_excel(path)

    df = df.dropna(how="all")
    if df.empty:
        return []

    entries = []

    if artist_column:
        if artist_column not in df.columns:
            raise ValueError(f"Column '{artist_column}' not found. Columns: {list(df.columns)}")
        for _, row in df.iterrows():
            val = row[artist_column]
            if pd.isna(val) or str(val).strip() == "":
                continue
            entries.append({"artist": str(val).strip()})
        return entries

    if song_column and song_artist_column:
        if song_column not in df.columns or song_artist_column not in df.columns:
            raise ValueError(f"Columns not found. Available: {list(df.columns)}")
        for _, row in df.iterrows():
            song = row[song_column]
            artist = row[song_artist_column]
            if pd.isna(song) or str(song).strip() == "":
                continue
            entries.append({
                "song": str(song).strip(),
                "artist": str(artist).strip() if not pd.isna(artist) else None,
            })
        return entries

    if song_artist_column:
        if song_artist_column not in df.columns:
            raise ValueError(
                f"Column '{song_artist_column}' not found. Columns: {list(df.columns)}"
            )
        for _, row in df.iterrows():
            val = row[song_artist_column]
            if pd.isna(val) or str(val).strip() == "":
                continue
            s = str(val).strip()
            if " - " in s:
                song, artist = s.split(" - ", 1)
                entries.append({"song": song.strip(), "artist": artist.strip()})
            else:
                entries.append({"song": s, "artist": None})
        return entries

    if song_column:
        if song_column not in df.columns:
            raise ValueError(
                f"Column '{song_column}' not found. Columns: {list(df.columns)}"
            )
        for _, row in df.iterrows():
            val = row[song_column]
            if pd.isna(val) or str(val).strip() == "":
                continue
            entries.append({"song": str(val).strip(), "artist": None})
        return entries

    # Default: use first column as artist names
    first = df.columns[0]
    for _, row in df.iterrows():
        val = row[first]
        if pd.isna(val) or str(val).strip() == "":
            continue
        entries.append({"artist": str(val).strip()})
    return entries
