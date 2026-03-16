import os
import requests
import logging
import time
from dotenv import load_dotenv

load_dotenv()

RADARR_URL = os.getenv("RADARR_URL")
API_KEY = os.getenv("RADARR_API_KEY")
CHECK_DELAY = int(os.getenv("CHECK_DELAY", 30))
MAX_SCORE = int(os.getenv("MAX_SCORE", 999999999))  # set to 0 to check everything

headers = {"X-Api-Key": API_KEY}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

logger = logging.getLogger(__name__)


def get_movie_file(movie_id):
    r = requests.get(
        f"{RADARR_URL}/api/v3/movieFile", headers=headers, params={"movieId": movie_id}
    )
    r.raise_for_status()
    files = r.json()
    if not files:
        return None
    return files[0]  # usually only one file per movie


def get_movies():
    logger.info("Fetching movies from Radarr...")
    r = requests.get(f"{RADARR_URL}/api/v3/movie", headers=headers)
    r.raise_for_status()
    movies = r.json()
    logger.info("Found %s movies in library", len(movies))
    return movies


def calculate_score(movie_file):
    formats = movie_file.get("customFormats", [])
    return sum(f.get("score", 0) for f in formats)


def search_releases(movie_id):
    r = requests.get(
        f"{RADARR_URL}/api/v3/release", headers=headers, params={"movieId": movie_id}
    )
    r.raise_for_status()
    return r.json()


def main():
    movies = get_movies()

    with open("results.txt", "w") as f:
        f.write("Movies with better releases available or current score 0:\n\n")

    for index, movie in enumerate(movies, start=1):
        movie_id = movie["id"]
        title = movie["title"]

        logger.info("Checking %s/%s: %s", index, len(movies), title)

        if not movie.get("movieFile"):
            logger.info("Skipping (no movie file yet)")
            continue

        # current_score = movie["movieFile"].get("customFormatScore", 0)

        movie_file = get_movie_file(movie_id)
        current_score = movie_file.get("customFormatScore", 0) if movie_file else 0
        logger.info("Current score: %s", current_score)

        if MAX_SCORE > 0 and current_score >= MAX_SCORE:
            logger.info(
                "Already at max score (%s >= %s) — skipping", current_score, MAX_SCORE
            )
            continue

        releases = search_releases(movie_id)

        best_release = None
        best_score = current_score

        for release in releases:
            score = release.get("customFormatScore", 0)

            if score > best_score:
                best_score = score
                best_release = release.get("title")

        if best_release:
            logger.info("Better release found! Writing to results.txt")
            with open("results.txt", "a") as f:
                f.write(
                    f"{title}\n"
                    f"Current score: {current_score}\n"
                    f"Best score: {best_score}\n"
                    f"Release: {best_release}\n\n"
                )
        else:
            logger.info("No better release found")
            if current_score == 0:
                logger.info("Current score is 0 - writing to results.txt")
                with open("results.txt", "a") as f:
                    f.write(
                        f"{title}\n"
                        f"Current score: 0\n"
                        f"Note: No better release found, but score is 0\n\n"
                    )

        if index < len(movies):
            logger.info("Sleeping %s seconds...", CHECK_DELAY)
            time.sleep(CHECK_DELAY)

    logger.info("Finished scanning")


if __name__ == "__main__":
    main()
