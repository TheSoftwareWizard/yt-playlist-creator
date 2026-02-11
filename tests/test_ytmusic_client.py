"""Tests for src.ytmusic_client."""
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.ytmusic_client import (
    add_to_playlist,
    create_playlist,
    get_client,
    search_song,
)


def test_get_client_file_not_found():
    with pytest.raises(FileNotFoundError, match="not found"):
        get_client("/no/existe/oauth.json")


def test_get_client_returns_ytmusic(tmp_path):
    (tmp_path / "oauth.json").write_text("{}")
    with patch("src.ytmusic_client.YTMusic") as mock_yt:
        get_client(tmp_path / "oauth.json")
        mock_yt.assert_called_once_with(str(tmp_path / "oauth.json"))


def test_search_song_returns_video_ids():
    yt = MagicMock()
    yt.search.return_value = [
        {"videoId": "abc", "title": "Song A", "artists": [{"name": "X"}]},
        {"videoId": "def", "title": "Song B", "year": 2020},
    ]
    got = search_song(yt, "query", limit=5)
    assert len(got) == 2
    assert got[0]["videoId"] == "abc" and got[0]["title"] == "Song A"
    assert got[1]["videoId"] == "def" and got[1]["year"] == 2020
    yt.search.assert_called_once_with("query", filter="songs", limit=5)


def test_search_song_skips_without_video_id():
    yt = MagicMock()
    yt.search.return_value = [
        {"title": "No id"},
        {"videoId": "ok", "title": "With id"},
    ]
    got = search_song(yt, "q", limit=5)
    assert len(got) == 1
    assert got[0]["videoId"] == "ok"


def test_search_song_skips_live_when_skip_live_true():
    yt = MagicMock()
    yt.search.return_value = [
        {"videoId": "a", "title": "Normal Song"},
        {"videoId": "b", "title": "Song (Live)"},
        {"videoId": "c", "title": "En vivo version"},
    ]
    got = search_song(yt, "q", skip_live=True)
    assert len(got) == 1
    assert got[0]["videoId"] == "a"


def test_search_song_allows_live_when_skip_live_false():
    yt = MagicMock()
    yt.search.return_value = [
        {"videoId": "a", "title": "Normal"},
        {"videoId": "b", "title": "Song (Live)"},
    ]
    got = search_song(yt, "q", skip_live=False)
    assert len(got) == 2


def test_search_song_filters_by_min_year():
    yt = MagicMock()
    yt.search.return_value = [
        {"videoId": "a", "title": "Old", "year": 2015},
        {"videoId": "b", "title": "New", "year": 2020},
    ]
    got = search_song(yt, "q", min_year=2018)
    assert len(got) == 1
    assert got[0]["videoId"] == "b"


def test_search_song_min_year_none_in_result_included():
    yt = MagicMock()
    yt.search.return_value = [
        {"videoId": "a", "title": "No year"},
    ]
    got = search_song(yt, "q", min_year=2018)
    assert len(got) == 1


def test_search_song_invalid_year_ignored():
    yt = MagicMock()
    yt.search.return_value = [
        {"videoId": "a", "title": "X", "year": "nope"},
    ]
    got = search_song(yt, "q")
    assert len(got) == 1
    assert got[0]["year"] is None


def test_create_playlist_returns_playlist_id():
    yt = MagicMock()
    yt.create_playlist.return_value = "PL123"
    got = create_playlist(yt, "Title", "Desc", privacy="PRIVATE")
    assert got == "PL123"
    yt.create_playlist.assert_called_once_with(
        title="Title",
        description="Desc",
        privacy_status="PRIVATE",
        video_ids=None,
    )


def test_create_playlist_with_initial_video_ids():
    yt = MagicMock()
    yt.create_playlist.return_value = "PL456"
    got = create_playlist(yt, "T", video_ids=["a", "b"])
    assert got == "PL456"
    yt.create_playlist.assert_called_once_with(
        title="T",
        description="",
        privacy_status="PRIVATE",
        video_ids=["a", "b"],
    )


def test_create_playlist_error_raises_runtime_error():
    yt = MagicMock()
    yt.create_playlist.return_value = {"error": "something"}
    with pytest.raises(RuntimeError, match="Error creating playlist"):
        create_playlist(yt, "T")


def test_add_to_playlist_calls_api():
    yt = MagicMock()
    yt.add_playlist_items.return_value = "ok"
    add_to_playlist(yt, "PL1", ["v1", "v2"], duplicates=False)
    yt.add_playlist_items.assert_called_once_with(
        "PL1",
        videoIds=["v1", "v2"],
        duplicates=False,
    )
