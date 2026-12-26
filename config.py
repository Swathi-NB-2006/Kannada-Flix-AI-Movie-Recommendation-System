"""
Central configuration for KannadaFlix AI.

All file paths, TMDB settings, ML feature weights, mood rules, and UI constants
live here so they are easy to tune and explain during a viva.
"""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

# Base project directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env (override=False keeps shell env if set)
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=False)

# Directories
DATA_DIR = BASE_DIR / "data"
POSTERS_DIR = DATA_DIR / "posters"
ASSETS_DIR = BASE_DIR / "assets"
VIEWS_DIR = BASE_DIR / "views"

# Data & artifact file paths
DB_PATH = DATA_DIR / "kannadaflix.db"
RECOMMENDER_ARTIFACT_PATH = DATA_DIR / "recommender_artifacts.joblib"
POSTER_INDEX_PATH = DATA_DIR / "poster_index.npz"
STYLE_CSS_PATH = ASSETS_DIR / "style.css"

# Ensure required data directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
POSTERS_DIR.mkdir(parents=True, exist_ok=True)

# TMDB API configuration
TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p"
TMDB_POSTER_THUMB_SIZE = "w342"
TMDB_POSTER_DETAIL_SIZE = "w500"
TMDB_BACKDROP_SIZE = "w1280"
TMDB_LANGUAGE_CODE = "kn"  # ISO 639-1 code for Kannada

# Data pipeline settings (no artificial low caps; TMDB /discover allows up to 500 pages)
TMDB_MAX_DISCOVER_PAGES = 500
DISCOVER_SORT_MODES = [
    "popularity.desc",
    "primary_release_date.desc",
    "vote_count.desc",
    "revenue.desc",
]
DISCOVER_YEAR_START = 1950
DISCOVER_TOP_PEOPLE_LIMIT = 150
DISCOVER_SEARCH_TERMS = [
    "prema", "raja", "katha", "manasu", "kannada", "ooru", "bangalore",
    "bengaluru", "mysore", "karnataka", "huduga", "hudugi", "love", "life",
    "nanna", "ninna", "ondu", "eradu", "muru", "belaku", "kanasu", "baalu",
    "geleya", "snehitha", "amma", "appa", "devaru", "kaadu", "kote",
    "surya", "chandra", "male", "mugilu", "bandhana", "mutthu", "rakta",
    "agni", "shanti", "kalyana", "sangama", "jeevana", "prayaana", "katera",
]
DATA_BUILD_MAX_WORKERS = 8
REQUEST_TIMEOUT_SECONDS = 12
REQUEST_MAX_RETRIES = 4
REQUEST_DELAY_SECONDS = 0.05  # Polite delay between TMDB requests

# TF-IDF & "Movie Soup" feature weighting (repeats normalized tokens)
SOUP_WEIGHTS = {
    "genres": 3,
    "director": 3,
    "cast": 2,
    "keywords": 2,
    "tagline": 1,
    "overview": 1,
}
MIN_SOUP_TOKENS_FOR_CONFIDENT_REC = 12

# Personalization weights (must sum to 1.0)
PERSONALIZATION_WEIGHTS = {
    "content_similarity": 0.60,
    "favorite_genre_match": 0.25,
    "normalized_rating": 0.15,
}
LIKED_RATING_THRESHOLD = 4.0  # Out of 5 stars

# Poster similarity weights (must sum to 1.0)
POSTER_SIMILARITY_WEIGHTS = {
    "dhash": 0.50,
    "histogram": 0.30,
    "layout": 0.20,
}
POSTER_LIKELY_MATCH_THRESHOLD = 0.78  # 78% combined visual similarity
MAX_UPLOADED_POSTER_MB = 10

# Mood Finder configuration (8 moods)
MOOD_CONFIG = {
    "Romantic": {
        "emoji": "❤️",
        "subtitle": "Love stories, heartfelt chemistry & melodies",
        "include_genres": ["Romance", "Music"],
        "exclude_genres": ["Horror"],
        "boost_keywords": [
            "love",
            "romance",
            "couple",
            "marriage",
            "heartbreak",
            "college",
            "crush",
            "wedding",
        ],
        "query": "romantic love story relationship emotion music couple marriage",
    },
    "Action": {
        "emoji": "🔥",
        "subtitle": "High-octane mass entertainers & heroic clashes",
        "include_genres": ["Action", "Adventure"],
        "exclude_genres": [],
        "boost_keywords": [
            "revenge",
            "gangster",
            "fight",
            "hero",
            "police",
            "underworld",
            "war",
            "action",
        ],
        "query": "action hero fight battle gangster revenge power justice",
    },
    "Comedy": {
        "emoji": "😂",
        "subtitle": "Laugh-out-loud humor & witty situations",
        "include_genres": ["Comedy"],
        "exclude_genres": [],
        "boost_keywords": [
            "comedy",
            "humor",
            "satire",
            "confusion",
            "friends",
            "funny",
            "parody",
        ],
        "query": "comedy funny humor hilarious friendship confusion family laugh",
    },
    "Thriller": {
        "emoji": "😱",
        "subtitle": "Edge-of-the-seat suspense & gripping twists",
        "include_genres": ["Thriller", "Crime"],
        "exclude_genres": [],
        "boost_keywords": [
            "murder",
            "investigation",
            "twist",
            "suspense",
            "serial killer",
            "kidnap",
            "chase",
            "conspiracy",
        ],
        "query": "thriller suspense crime investigation murder mystery twist chase",
    },
    "Emotional": {
        "emoji": "😢",
        "subtitle": "Deep human drama, sacrifice & touching bonds",
        "include_genres": ["Drama"],
        "exclude_genres": [],
        "boost_keywords": [
            "mother",
            "father",
            "sacrifice",
            "loss",
            "friendship",
            "struggle",
            "village",
            "tears",
            "poverty",
        ],
        "query": "emotional drama family sacrifice loss grief friendship struggle hope",
    },
    "Family": {
        "emoji": "👨‍👩‍👧‍👦",
        "subtitle": "Warm stories everyone at home can enjoy together",
        "include_genres": ["Family", "Drama", "Comedy"],
        "exclude_genres": ["Horror"],
        "boost_keywords": [
            "family",
            "father",
            "mother",
            "tradition",
            "village",
            "siblings",
            "joint family",
            "festival",
        ],
        "query": "family values parents siblings home bonding tradition warmth",
    },
    "Mystery": {
        "emoji": "🕵️",
        "subtitle": "Puzzles, secrets & detective investigations",
        "include_genres": ["Mystery", "Crime", "Thriller"],
        "exclude_genres": [],
        "boost_keywords": [
            "detective",
            "mystery",
            "secret",
            "clue",
            "missing",
            "folklore",
            "supernatural",
            "crime",
        ],
        "query": "mystery detective clue secret missing investigation folklore puzzle",
    },
    "Feel-good": {
        "emoji": "✨",
        "subtitle": "Uplifting, wholesome & cheerful cinema",
        "include_genres": ["Comedy", "Family", "Romance", "Music"],
        "exclude_genres": ["Horror", "Thriller"],
        "boost_keywords": [
            "friendship",
            "dream",
            "journey",
            "music",
            "joy",
            "inspiration",
            "travel",
            "slice of life",
        ],
        "query": "feel good uplifting friendship dream music travel joy positive hope",
    },
}

# UI configuration
APP_NAME = "KannadaFlix AI"
APP_TAGLINE = "Smart Kannada Movie Discovery & Recommendation System"
CARDS_PER_ROW = 5
RAIL_CARD_LIMIT = 10


def get_tmdb_api_key() -> str:
    """Read TMDB_API_KEY freshly from .env / environment."""
    load_dotenv(dotenv_path=ENV_PATH, override=True)
    return os.getenv("TMDB_API_KEY", "").strip()
