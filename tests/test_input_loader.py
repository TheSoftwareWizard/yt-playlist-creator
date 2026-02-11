"""Tests for src.input_loader."""
import pandas as pd
import pytest

from src.input_loader import load_artists_or_songs


def test_file_not_found():
    with pytest.raises(FileNotFoundError, match="not found"):
        load_artists_or_songs("/no/existe/archivo.csv")


def test_csv_empty_returns_empty_list(tmp_path):
    (tmp_path / "empty.csv").write_text("Artist\n")
    assert load_artists_or_songs(tmp_path / "empty.csv") == []


def test_csv_default_first_column_artists(tmp_path):
    (tmp_path / "artists.csv").write_text("Artist\nOasis\nRadiohead\n")
    got = load_artists_or_songs(tmp_path / "artists.csv")
    assert got == [{"artist": "Oasis"}, {"artist": "Radiohead"}]


def test_csv_explicit_artist_column(tmp_path):
    (tmp_path / "a.csv").write_text("Name,Year\nOasis,1990\n")
    got = load_artists_or_songs(tmp_path / "a.csv", artist_column="Name")
    assert got == [{"artist": "Oasis"}]


def test_csv_artist_column_not_found(tmp_path):
    (tmp_path / "a.csv").write_text("Artist\nOasis\n")
    with pytest.raises(ValueError, match="Column 'Name' not found"):
        load_artists_or_songs(tmp_path / "a.csv", artist_column="Name")


def test_csv_song_and_artist_columns(tmp_path):
    (tmp_path / "songs.csv").write_text("Song,Artist\nWonderwall,Oasis\nCreep,Radiohead\n")
    got = load_artists_or_songs(
        tmp_path / "songs.csv",
        song_column="Song",
        song_artist_column="Artist",
    )
    assert got == [
        {"song": "Wonderwall", "artist": "Oasis"},
        {"song": "Creep", "artist": "Radiohead"},
    ]


def test_csv_song_artist_column_missing_artist(tmp_path):
    (tmp_path / "s.csv").write_text("Song,Artist\nSolo,\n")
    got = load_artists_or_songs(
        tmp_path / "s.csv",
        song_column="Song",
        song_artist_column="Artist",
    )
    assert got == [{"song": "Solo", "artist": None}]


def test_csv_song_artist_column_single_column_with_dash(tmp_path):
    (tmp_path / "one.csv").write_text("Track\nWonderwall - Oasis\nCreep - Radiohead\n")
    got = load_artists_or_songs(tmp_path / "one.csv", song_artist_column="Track")
    assert got == [
        {"song": "Wonderwall", "artist": "Oasis"},
        {"song": "Creep", "artist": "Radiohead"},
    ]


def test_csv_song_artist_column_single_column_no_dash(tmp_path):
    (tmp_path / "one.csv").write_text("Track\nUnknown Song\n")
    got = load_artists_or_songs(tmp_path / "one.csv", song_artist_column="Track")
    assert got == [{"song": "Unknown Song", "artist": None}]


def test_csv_song_column_only(tmp_path):
    (tmp_path / "s.csv").write_text("Song\nWonderwall\n")
    got = load_artists_or_songs(tmp_path / "s.csv", song_column="Song")
    assert got == [{"song": "Wonderwall", "artist": None}]


def test_csv_skips_empty_and_strips(tmp_path):
    (tmp_path / "a.csv").write_text("Artist\n  Oasis  \n\nRadiohead\n")
    got = load_artists_or_songs(tmp_path / "a.csv")
    assert got == [{"artist": "Oasis"}, {"artist": "Radiohead"}]


def test_csv_columns_not_found_song_mode(tmp_path):
    (tmp_path / "a.csv").write_text("A,B\nx,y\n")
    with pytest.raises(ValueError, match="Columns not found"):
        load_artists_or_songs(
            tmp_path / "a.csv",
            song_column="Song",
            song_artist_column="Artist",
        )


def test_excel_default_first_column_artists(tmp_path):
    df = pd.DataFrame({"Artist": ["Oasis", "Radiohead"]})
    df.to_excel(tmp_path / "artists.xlsx", index=False)
    got = load_artists_or_songs(tmp_path / "artists.xlsx")
    assert got == [{"artist": "Oasis"}, {"artist": "Radiohead"}]


def test_excel_song_and_artist_columns(tmp_path):
    df = pd.DataFrame({
        "Song": ["Wonderwall", "Creep"],
        "Artist": ["Oasis", "Radiohead"],
    })
    df.to_excel(tmp_path / "songs.xlsx", index=False)
    got = load_artists_or_songs(
        tmp_path / "songs.xlsx",
        song_column="Song",
        song_artist_column="Artist",
    )
    assert got == [
        {"song": "Wonderwall", "artist": "Oasis"},
        {"song": "Creep", "artist": "Radiohead"},
    ]


def test_excel_empty_after_dropna(tmp_path):
    df = pd.DataFrame({"A": [float("nan"), float("nan")]})
    df.to_excel(tmp_path / "empty.xlsx", index=False)
    assert load_artists_or_songs(tmp_path / "empty.xlsx") == []
