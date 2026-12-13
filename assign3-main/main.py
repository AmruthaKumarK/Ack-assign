
import csv
import sqlite3
from pathlib import Path

# File locations
BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "music_album_collection.csv"
DB_FILE = BASE_DIR / "music-album.db"


def create_database(connection):
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS albums (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            release_year INTEGER,
            genre TEXT,
            format TEXT
        )
    """)

    connection.commit()
    print("Albums table created successfully.")


def import_albums(connection):
    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"CSV file not found: {CSV_FILE}"
        )

    cursor = connection.cursor()
    inserted = 0
    skipped = 0

    with open(CSV_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "id", "title", "artist",
            "release_year", "genre", "format"
        }

        if not reader.fieldnames or not required_columns.issubset(
            set(reader.fieldnames)
        ):
            raise ValueError("CSV headers do not match the expected columns.")

        for row in reader:
            try:
                album_id = int(row["id"])
                title = row["title"].strip()
                artist = row["artist"].strip()
                year = int(row["release_year"])
                genre = row["genre"].strip()
                album_format = row["format"].strip()

                if not title or not artist:
                    skipped += 1
                    continue

                cursor.execute("""
                    INSERT OR IGNORE INTO albums
                    (id, title, artist, release_year, genre, format)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    album_id,
                    title,
                    artist,
                    year,
                    genre,
                    album_format
                ))

                if cursor.rowcount == 1:
                    inserted += 1
                else:
                    skipped += 1

            except (ValueError, TypeError, KeyError):
                skipped += 1

    connection.commit()

    print(f"\nRecords inserted: {inserted}")
    print(f"Records skipped: {skipped}")


def display_albums(connection):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, title, artist, release_year, genre, format
        FROM albums
        ORDER BY id
    """)

    records = cursor.fetchall()

    print("\nMUSIC ALBUM COLLECTION")
    print("-" * 100)

    for album in records:
        print(
            f"ID: {album[0]} | "
            f"Title: {album[1]} | "
            f"Artist: {album[2]} | "
            f"Year: {album[3]} | "
            f"Genre: {album[4]} | "
            f"Format: {album[5]}"
        )

    print("-" * 100)
    print(f"Total albums in database: {len(records)}")


def main():
    print("Starting Music Album CSV Import...\n")

    try:
        with sqlite3.connect(DB_FILE) as connection:
            print("Database connection established.")

            create_database(connection)
            import_albums(connection)
            display_albums(connection)

        print("\nImport completed successfully.")

    except (FileNotFoundError, ValueError, sqlite3.Error) as error:
        print(f"\nError: {error}")


if __name__ == "__main__":
    main()
