import asyncio
from winsdk.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as MediaManager


async def get_now_playing():
    """Ask Windows for the current media session."""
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


def main():
    now_playing = asyncio.run(get_now_playing())

    if not now_playing:
        print("No media session found.")
        return

    print("Title :", now_playing["title"])
    print("Artist:", now_playing["artist"])
    print("Album :", now_playing["album"])


if __name__ == "__main__":
    main()
