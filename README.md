# LyricsFinder

A Windows-focused Python toolkit for reading embedded lyrics from MP3 files.

It includes:

- **Manual LyricsFinder** — paste or drag an MP3 path into the terminal.
- **Now Playing Test** — asks Windows what song is currently playing.
- **Auto LyricsFinder** — detects the current song, searches your music folders, then displays embedded lyrics.

## Folder Contents

```text
LyricsFinder/
├── auto_lyrics.py
├── manual_lyrics.py
├── now_playing.py
├── lyrics_engine.py
├── config.json
├── requirements.txt
├── LyricsFinder_Auto.bat
├── LyricsFinder_Manual.bat
├── NowPlaying_Test.bat
└── README.md
```

## Requirements

- Windows
- Python 3.11+
- MP3 files with embedded ID3 lyrics

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Or manually:

```powershell
python -m pip install mutagen winsdk
```

## 1. Manual LyricsFinder

Run:

```powershell
python manual_lyrics.py
```

Or double-click:

```text
LyricsFinder_Manual.bat
```

Then paste or drag an MP3 path:

```text
>> Enter Song URL (or "q" to quit): "E:\METAL\Crowbar - Obedience Thru Suffering\Crowbar - Feeding Fear.mp3"
```

The app displays:

- Song title
- Artist
- Album
- File path
- Embedded lyrics

## 2. Now Playing Test

Play music in Windows Media Player, then run:

```powershell
python now_playing.py
```

Or double-click:

```text
NowPlaying_Test.bat
```

Expected output:

```text
Title : Counting Daze
Artist: Crowbar
Album : Sonic Excess In Its Purest Form
```

## 3. Auto LyricsFinder

Run:

```powershell
python auto_lyrics.py
```

Or double-click:

```text
LyricsFinder_Auto.bat
```

The app will:

1. Ask Windows for the current song.
2. Search your indexed music folders.
3. Find the matching MP3.
4. Read the embedded lyrics.
5. Display them in the terminal.

## Configuring Music Folders

Edit `config.json`:

```json
{
  "music_roots": [
    "E:\\METAL",
    "E:\\HIP-HOP"
  ]
}
```

Add or remove folders as needed.

## Auto Mode Controls

```text
Enter  = detect current song and show lyrics
r      = rebuild the music index
q      = quit
```

The first auto search may scan your folders and create:

```text
music_index.json
```

After that, searches are faster because the app reuses the index.

Use `r` when you add new music or change metadata.

## Notes

LyricsFinder reads **embedded lyrics only**.

If the MP3 has no embedded `USLT` lyrics frame, it will show:

```text
No embedded lyrics found.
```

Windows Now Playing depends on whether the media player exposes media session data. Windows Media Player usually does.

## Future Ideas

- Auto-refresh when the song changes.
- Album artwork extraction.
- Search within lyrics.
- Export lyrics to `.txt`.
- GUI version.
- Better fuzzy matching.
