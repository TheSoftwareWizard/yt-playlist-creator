# YouTube Music Playlist Creator

Create YouTube Music playlists from Excel or CSV files. The script looks up artists or songs on YouTube Music and builds a playlist.

## Requirements

- Python 3.10+
- YouTube Music (Google) account

## Install

```bash
cd yt-playlist-creator
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## OAuth setup

Uses **ytmusicapi** (unofficial). Since November 2024 you need a Google **Client ID** and **Client Secret** (OAuth for "TVs and Limited Input devices").

### 1. Get Client ID and Client Secret

1. Go to [Google Cloud Console – Credentials](https://console.cloud.google.com/apis/credentials) (same Google account as YouTube Music).
2. Create a project (or pick one): "Select a project" → "New Project" → e.g. "YT Music Playlist".
3. Enable **YouTube Data API v3**: "APIs & Services" → "Library" → search "YouTube Data API v3" → Enable.
4. Create OAuth credentials:
   - "Credentials" → "Create Credentials" → **"OAuth client ID"**.
   - If asked, configure consent screen: "External", app name and email, Save.
   - Application type: **"TVs and Limited Input devices"**.
   - Create. Copy the **Client ID** and **Client Secret**.

### 2. Generate oauth.json

```bash
ytmusicapi oauth
```

Paste Client ID and Client Secret when prompted, then open the URL in your browser, sign in, and paste the code. This creates `oauth.json`. Do not commit it (it is in `.gitignore`).

To re-authenticate later, run `ytmusicapi oauth` again.

## Usage

### Artists mode (top N songs per artist)

One column of artist names (or use first column by default):

```bash
python main.py artists.csv "My playlist"
python main.py sheet.xlsx "Top 2020" --artist-column Artist
python main.py artists.xlsx "Recent" -a Artist --songs-per-artist 3 --min-year 2018
```

### Songs mode (one row = one song)

```bash
python main.py songs.xlsx "Setlist" --song-column Song --song-artist-column Artist
python main.py list.csv "Playlist" --song-artist-column "Song - Artist"
```

### Options

| Option | Description |
|--------|-------------|
| `-d`, `--description` | Playlist description |
| `--min-year` | Only songs from this year onward |
| `--allow-live` | Include live versions (default: exclude) |
| `--public` | Public playlist (default: private) |
| `--oauth path` | Path to oauth.json |

## File format

- **Artists**: one column (or `--artist-column`) with one artist name per row.
- **Songs**: two columns (`--song-column` and `--song-artist-column`), or one column with `Song - Artist` (`--song-artist-column`).

See `examples/` for sample files.

## Notes

- Not an official Google API; ytmusicapi may break if YouTube Music changes; keep the library updated.
- If login expires, run `ytmusicapi oauth` again.
- Live versions are excluded by default; use `--allow-live` to include them.
