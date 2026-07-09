from pathlib import Path
from mutagen.id3 import ID3NoHeaderError
from lyrics_engine import print_logo, show_file


def main():
    print_logo()

    while True:
        file_path = input('\n>> Enter Song URL (or "q" to quit): ').strip().strip('"')

        if file_path.lower() == "q":
            print("\nGoodbye!")
            break

        file_path = Path(file_path)

        if not file_path.exists():
            print("\nFile not found.")
            continue

        try:
            show_file(file_path)
        except ID3NoHeaderError:
            print("\nThis MP3 has no ID3 metadata.")
        except Exception as error:
            print(f"\nCould not read this file: {error}")


if __name__ == "__main__":
    main()
