"""Tests for src.playlist_builder."""
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.playlist_builder import build_playlist_from_file


@patch("src.playlist_builder.get_client")
@patch("src.playlist_builder.load_artists_or_songs")
def test_build_playlist_empty_file_raises(load_mock, get_mock, tmp_path):
    (tmp_path / "empty.csv").write_text("Artist\n")
    load_mock.return_value = []
    with pytest.raises(ValueError, match="No entries found"):
        build_playlist_from_file(tmp_path / "empty.csv", "My Playlist", oauth_path=tmp_path / "oauth.json")
    load_mock.assert_called_once()
    get_mock.assert_not_called()


@patch("src.playlist_builder.add_to_playlist")
@patch("src.playlist_builder.create_playlist")
@patch("src.playlist_builder.search_song")
@patch("src.playlist_builder.get_client")
@patch("src.playlist_builder.load_artists_or_songs")
def test_build_playlist_artist_mode(load_mock, get_mock, search_mock, create_mock, add_mock, tmp_path):
    (tmp_path / "artists.csv").write_text("Artist\nOasis\n")
    (tmp_path / "oauth.json").write_text("{}")
    load_mock.return_value = [{"artist": "Oasis"}]
    get_mock.return_value = yt = MagicMock()
    search_mock.return_value = [
        {"videoId": "v1", "title": "A"},
        {"videoId": "v2", "title": "B"},
    ]
    create_mock.return_value = "PL123"

    pid = build_playlist_from_file(
        tmp_path / "artists.csv",
        "Title",
        oauth_path=tmp_path / "oauth.json",
        songs_per_artist=2,
    )

    assert pid == "PL123"
    load_mock.assert_called_once()
    search_mock.assert_called_once_with(
        yt, "Oasis", limit=2, min_year=None, skip_live=True
    )
    create_mock.assert_called_once_with(
        yt, "Title", description="", privacy="PRIVATE"
    )
    add_mock.assert_called_once_with(yt, "PL123", ["v1", "v2"], duplicates=False)


@patch("src.playlist_builder.add_to_playlist")
@patch("src.playlist_builder.create_playlist")
@patch("src.playlist_builder.search_song")
@patch("src.playlist_builder.get_client")
@patch("src.playlist_builder.load_artists_or_songs")
def test_build_playlist_song_mode(load_mock, get_mock, search_mock, create_mock, add_mock, tmp_path):
    (tmp_path / "songs.csv").write_text("x\n")
    (tmp_path / "oauth.json").write_text("{}")
    load_mock.return_value = [
        {"song": "Wonderwall", "artist": "Oasis"},
        {"song": "Creep", "artist": "Radiohead"},
    ]
    get_mock.return_value = yt = MagicMock()
    search_mock.side_effect = [
        [{"videoId": "w1", "title": "Wonderwall"}],
        [{"videoId": "c1", "title": "Creep"}],
    ]
    create_mock.return_value = "PL456"

    pid = build_playlist_from_file(
        tmp_path / "songs.csv",
        "Setlist",
        oauth_path=tmp_path / "oauth.json",
    )

    assert pid == "PL456"
    assert search_mock.call_count == 2
    search_mock.assert_any_call(yt, "Oasis Wonderwall", limit=1, min_year=None, skip_live=True)
    search_mock.assert_any_call(yt, "Radiohead Creep", limit=1, min_year=None, skip_live=True)
    add_mock.assert_called_once_with(yt, "PL456", ["w1", "c1"], duplicates=False)


@patch("src.playlist_builder.get_client")
@patch("src.playlist_builder.load_artists_or_songs")
def test_build_playlist_no_songs_found_raises(load_mock, get_mock, tmp_path):
    (tmp_path / "artists.csv").write_text("Artist\nOasis\n")
    (tmp_path / "oauth.json").write_text("{}")
    load_mock.return_value = [{"artist": "Oasis"}]
    get_mock.return_value = yt = MagicMock()
    with patch("src.playlist_builder.search_song", return_value=[]):
        with pytest.raises(ValueError, match="No songs found"):
            build_playlist_from_file(
                tmp_path / "artists.csv",
                "Title",
                oauth_path=tmp_path / "oauth.json",
            )


@patch("src.playlist_builder.add_to_playlist")
@patch("src.playlist_builder.create_playlist")
@patch("src.playlist_builder.search_song")
@patch("src.playlist_builder.get_client")
@patch("src.playlist_builder.load_artists_or_songs")
def test_build_playlist_deduplicates_video_ids(load_mock, get_mock, search_mock, create_mock, add_mock, tmp_path):
    (tmp_path / "oauth.json").write_text("{}")
    load_mock.return_value = [{"artist": "A"}, {"artist": "B"}]
    get_mock.return_value = yt = MagicMock()
    # same videoId returned for both artists (e.g. collaboration)
    search_mock.return_value = [{"videoId": "same", "title": "X"}]
    create_mock.return_value = "PL789"

    pid = build_playlist_from_file(
        tmp_path / "x.csv",
        "Title",
        oauth_path=tmp_path / "oauth.json",
        songs_per_artist=1,
    )

    assert pid == "PL789"
    add_mock.assert_called_once_with(yt, "PL789", ["same"], duplicates=False)


@patch("src.playlist_builder.add_to_playlist")
@patch("src.playlist_builder.create_playlist")
@patch("src.playlist_builder.search_song")
@patch("src.playlist_builder.get_client")
@patch("src.playlist_builder.load_artists_or_songs")
def test_build_playlist_batches_over_50(load_mock, get_mock, search_mock, create_mock, add_mock, tmp_path):
    (tmp_path / "oauth.json").write_text("{}")
    load_mock.return_value = [{"artist": f"A{i}"} for i in range(3)]
    get_mock.return_value = yt = MagicMock()
    # 30 videos per artist = 90 total -> 2 batches of 50 + 40
    search_mock.side_effect = [
        [{"videoId": f"v{i}_{j}", "title": "x"} for j in range(30)] for i in range(3)
    ]
    create_mock.return_value = "PLbatch"

    build_playlist_from_file(
        tmp_path / "x.csv",
        "Title",
        oauth_path=tmp_path / "oauth.json",
        songs_per_artist=30,
    )

    assert add_mock.call_count == 2  # 50 + 40
    first_batch = add_mock.call_args_list[0][0][2]
    second_batch = add_mock.call_args_list[1][0][2]
    assert len(first_batch) == 50
    assert len(second_batch) == 40
    assert len(first_batch) + len(second_batch) == 90
