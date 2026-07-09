import asyncio
import json
import re
import ast
import requests
from mutagen.id3 import ID3, USLT, ID3NoHeaderError
from pathlib import Path
from winsdk.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as MediaManager
from lyrics_engine import get_text, print_box, print_logo, show_file


CONFIG_PATH = Path(__file__).with_name("config.json")
INDEX_PATH = Path(__file__).with_name("music_index.json")


def normalize(text):
    """Make text easier to compare."""
    text = str(text or "").lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def read_mp3_metadata(mp3_path):
    """Read searchable metadata from an MP3."""
    audio = ID3(mp3_path)

    return {
        "path": str(mp3_path),
        "title": get_text(audio, "TIT2", ""),
        "artist": get_text(audio, "TPE1", ""),
        "album": get_text(audio, "TALB", ""),
    }


def build_index():
    """Scan music folders and save a searchable index."""
    config = load_config()
    roots = [Path(root) for root in config["music_roots"]]
    songs = []

    print_box("INDEX", "Scanning music folders. This may take a moment.")

    for root in roots:
        if not root.exists():
            print(f"Missing folder: {root}")
            continue

        for mp3 in root.rglob("*.mp3"):
            try:
                data = read_mp3_metadata(mp3)
                data["title_key"] = normalize(data["title"])
                data["artist_key"] = normalize(data["artist"])
                data["album_key"] = normalize(data["album"])
                data["file_key"] = normalize(mp3.stem)
                songs.append(data)
            except (ID3NoHeaderError, Exception):
                continue

    with open(INDEX_PATH, "w", encoding="utf-8") as file:
        json.dump(songs, file, indent=2, ensure_ascii=False)

    print_box("INDEX COMPLETE", f"Indexed {len(songs)} songs.")
    return songs


def load_index():
    if not INDEX_PATH.exists():
        return build_index()

    with open(INDEX_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def find_song(index, title, artist, album):
    """Find the best matching MP3 from the local index."""
    title_key = normalize(title)
    artist_key = normalize(artist)
    album_key = normalize(album)

    best_song = None
    best_score = 0

    for song in index:
        score = 0

        if title_key and title_key == song.get("title_key"):
            score += 5
        elif title_key and title_key in song.get("file_key", ""):
            score += 3

        if artist_key and artist_key == song.get("artist_key"):
            score += 4
        elif artist_key and artist_key in song.get("file_key", ""):
            score += 2

        if album_key and album_key == song.get("album_key"):
            score += 2

        if score > best_score:
            best_score = score
            best_song = song

    # Score 7 means title+artist matched, or title+file+album matched fairly well.
    if best_score >= 7:
        return best_song

    return None


async def get_now_playing():
    sessions = await MediaManager.request_async()
    current_session = sessions.get_current_session()

    if current_session is None:
        return None

    info = await current_session.try_get_media_properties_async()

    return {
        "title": info.title,
        "artist": info.artist,
        "album": info.album_title,
    }

def fetch_lyrics(artist, title, album=None):
    params = {
        "artist_name": artist,
        "track_name": title,
    }

    if album:
        params["album_name"] = album

    try:
        r = requests.get(
            "https://lrclib.net/api/search",
            params=params,
            timeout=20
        )
        r.raise_for_status()
    except requests.exceptions.Timeout:
        print("Lyrics search timed out. Skipping this song.")
        return None
    except requests.exceptions.RequestException as error:
        print(f"Lyrics search failed: {error}")
        return None

    results = r.json()
    if not results:
        return None

    best = results[0]
    return best.get("plainLyrics") or best.get("syncedLyrics")

def clean_lyrics_text(lyrics):
    if not lyrics:
        return lyrics

    lyrics = str(lyrics).strip()

    try:
        while (
            (lyrics.startswith('"') and lyrics.endswith('"')) or
            (lyrics.startswith("'") and lyrics.endswith("'"))
        ):
            lyrics = ast.literal_eval(lyrics)
            lyrics = str(lyrics).strip()
    except Exception:
        pass

    lyrics = lyrics.replace('\\"', '"')
    lyrics = lyrics.replace("\\n", "\n")
    lyrics = lyrics.replace("\\r", "\n")
    lyrics = lyrics.strip().strip('"').strip()

    lyrics = re.sub(r" {2,}", "\n", lyrics)
    lyrics = re.sub(r"\n{3,}", "\n\n", lyrics)

    return lyrics.strip()



def preview_lyrics(lyrics):
    print_box("LYRICS PREVIEW", lyrics)


def edit_lyrics(initial_text=""):
    print("\nPaste corrected lyrics below.")
    print("Press Enter twice if you want to start fresh.")
    print("Type END on its own line when finished.\n")

    if initial_text:
        print(initial_text)
        print("\n--- Paste edited lyrics below ---\n")

    lines=[]
    while True:
        line=input()
        if line.strip().upper()=="END":
            break
        lines.append(line)

    edited="\n".join(lines).strip()
    return edited if edited else initial_text


def confirm_embed_lyrics(mp3_path, lyrics):
    preview_lyrics(lyrics)
    choice=input('\nEmbed these lyrics? [y]es / [e]dit / [s]kip: ').strip().lower()

    if choice=="s":
        print("Skipped.")
        return False

    if choice=="e":
        lyrics=edit_lyrics(lyrics)

    embed_lyrics(mp3_path, lyrics)
    print("✓ Lyrics embedded.")
    return True

def embed_lyrics(mp3_path, lyrics):
    try:
        tags = ID3(mp3_path)
    except ID3NoHeaderError:
        tags = ID3()

    tags.delall("USLT")

    tags.add(USLT(
        encoding=3,
        lang="eng",
        desc="lyrics",
        text=lyrics
    ))

    tags.save(mp3_path)


def auto_embed_missing_lyrics(mp3_path, artist, title, album=None):
    print("No lyrics embedded.")
    print("Searching...")

    lyrics = fetch_lyrics(artist, title, album)

    if lyrics:
        lyrics = clean_lyrics_text(lyrics)

    if not lyrics:
        print("No lyrics found.")
        return False

    print("✓ Found lyrics.")
    return confirm_embed_lyrics(mp3_path, lyrics)

    

def overwrite_lyrics_manually(mp3_path):
    lyrics=edit_lyrics()
    if not lyrics:
        print("Cancelled.")
        return False
    embed_lyrics(mp3_path, lyrics)
    print("✓ Lyrics overwritten.")
    return True

def main():
    print_logo()

    while True:
        command = input('\n>> Press Enter for current song, "e" to edit lyrics, "f" to fetch/overwrite lyrics, "e" to edit lyrics, "r" to rebuild index, or "q" to quit: ').strip().lower()

        if command == "q":
            print("\nGoodbye!")
            break

        if command == "r":
            index = build_index()
        else:
            index = load_index()

        now_playing = asyncio.run(get_now_playing())

        if not now_playing:
            print_box("NOW PLAYING", "No media session found.")
            continue

        now_info = (
            f"Song: {now_playing['title']}\n"
            f"Artist: {now_playing['artist']}\n"
            f"Album: {now_playing['album']}"
        )
        print_box("NOW PLAYING", now_info)

        match = find_song(
            index,
            now_playing["title"],
            now_playing["artist"],
            now_playing["album"],
        )

        if not match:
            print_box("SEARCH", "Could not find a matching MP3 in your indexed folders. Try rebuilding the index with 'r'.")
            continue

        if command == "e":
            if overwrite_lyrics_manually(match["path"]):
                print()
                show_file(match["path"])
            continue

        if not show_file(match["path"]):
            if auto_embed_missing_lyrics(
                match["path"],
                match["artist"],
                match["title"],
                match["album"]
            ):
                print()
                show_file(match["path"])


if __name__ == "__main__":
    main()
