from pathlib import Path
from textwrap import wrap
from mutagen.id3 import ID3, USLT


BOX_WIDTH = 86


def get_text(audio, frame_id, fallback="Unknown"):
    """Safely retrieve text from an ID3 frame."""
    frame = audio.get(frame_id)

    if frame and getattr(frame, "text", None):
        return str(frame.text[0])

    return fallback


def print_logo():
    print(r"""
╔════════════════════════════════════════════════════════════╗
║                       LYRICS FINDER                        ║
║          Read embedded MP3 lyrics from ID3 metadata        ║
╚════════════════════════════════════════════════════════════╝
""")


def print_box(title, content, width=BOX_WIDTH):
    """Print text inside a simple ASCII box."""
    print("+" + "-" * width + "+")
    print("|" + title.center(width) + "|")
    print("+" + "-" * width + "+")

    for line in str(content).splitlines() or [""]:
        if not line:
            print("| " + " " * (width - 2) + " |")
            continue

        # Wrap long lines instead of cutting them off.
        for wrapped_line in wrap(line, width=width - 2) or [""]:
            print("| " + wrapped_line.ljust(width - 2) + " |")

    print("+" + "-" * width + "+")


def read_track(file_path):
    """Read title, artist, album, and lyrics from an MP3 file."""
    file_path = Path(file_path)
    audio = ID3(file_path)

    track = {
        "path": file_path,
        "title": get_text(audio, "TIT2"),
        "artist": get_text(audio, "TPE1"),
        "album": get_text(audio, "TALB"),
        "lyrics": None,
    }

    for tag in audio.values():
        if isinstance(tag, USLT):
            track["lyrics"] = tag.text
            break

    return track


def display_track(track):
    """Display track metadata and lyrics."""
    info = (
        f"Song: {track['title']}\n"
        f"Artist: {track['artist']}\n"
        f"Album: {track['album']}\n"
        f"File: {track['path']}"
    )

    print_box("NOW PLAYING", info)

    if track["lyrics"]:
        print_box("LYRICS", track["lyrics"])
    else:
        print_box("LYRICS", "No embedded lyrics found.")


def show_file(file_path):
    """Read and display one MP3 file."""
    track = read_track(file_path)
    display_track(track)

    return bool(track["lyrics"])
