# KannadaFlix AI — Smart Kannada Movie Discovery & Recommendation System

A lightweight, demo-ready **AI/ML Kannada movie discovery web application** built with Python, Streamlit, Scikit-learn, SQLite, Pillow, and the real TMDB API (`with_original_language=kn`). Runs smoothly on a normal student laptop without a GPU.

---

## Key Features
1. **Real Kannada Movie Dataset (TMDB + SQLite Cache):** Fetches Kannada-language movies (`with_original_language=kn`) across popular and latest releases, enriches them with cast, director, keywords, runtime, and YouTube trailers, and caches poster thumbnails locally.
2. **ML Content-Based Recommender:** Builds a weighted "movie soup" profile (normalized cast, director, genres, keywords, tagline, overview) using **TF-IDF (`ngram_range=(1,2)`)** and **Cosine Similarity**.
3. **Kannada Movie DNA & Explainability:** Displays each movie's visual DNA strands and explains every recommendation using only verified metadata overlaps (shared genres, cast, director, keywords, or storyline themes).
4. **Mood Finder:** Interactive emoji mood tiles (Romantic, Action, Comedy, Thriller, Emotional, Family, Mystery, Feel-good) combining genre rules, keyword boosting, and TF-IDF tone similarity.
5. **Poster-Based Visual Discovery:** Upload any movie poster (JPG/PNG/WebP) to find visually similar Kannada posters using **Pillow + NumPy** (64-bit dHash + 8×8×8 RGB histogram + 8×8 spatial layout).
6. **Smart Search & Live TMDB Import:** Partial and typo-tolerant fuzzy search across titles, original Kannada titles, actors, and directors, plus optional live TMDB import.
7. **Watchlist & Personalized "For You" Picks:** Local SQLite watchlist (`To Watch` / `Watched`), 5-star ratings, favorite genre preferences, and weighted personalized ranking.

---

## Step 1: Get a Free TMDB API Key
1. Create a free account at [themoviedb.org](https://www.themoviedb.org/signup).
2. Log in and go to **Settings → API** ([themoviedb.org/settings/api](https://www.themoviedb.org/settings/api)).
3. Request a **Developer** API key (fill the short form with "Personal/Academic project").
4. Copy either:
   - Your **API Key (v3 auth)** (32-character string), **OR**
   - Your **API Read Access Token (v4 auth)** (long token starting with `eyJ...`).
   *(KannadaFlix AI automatically supports both!)*

---

## Step 2: Configure `.env`
1. Inside `kannadaflix_ai/`, copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Open `.env` in Notepad or VS Code and paste your key:
   ```env
   TMDB_API_KEY=your_actual_tmdb_key_here
   ```
   *(You can also paste the key directly in the app's setup screen on first launch.)*

---

## Step 3: Run on Windows (PowerShell)

### Option A — Automated Script
```powershell
cd kannadaflix_ai
.\setup_and_run.ps1
```

If PowerShell blocks the script with an **Execution Policy** error (`running scripts is disabled on this system`), run this once for the current terminal session:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup_and_run.ps1
```

### Option B — Manual Commands
```powershell
cd kannadaflix_ai
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Optional: pre-build dataset from CLI before launching UI
python -m src.data_builder

# Launch the web app
streamlit run app.py
```

---

## Troubleshooting
- **`python` opens Microsoft Store / "file cannot be accessed":** Install Python 3.10+ from [python.org](https://www.python.org/downloads/) with **"Add Python to PATH"** checked, or disable the App Execution Alias for `python.exe` in Windows Settings → Apps → Advanced app settings → App execution aliases.
- **TMDB 401 Unauthorized:** Verify there are no extra spaces or quotes around `TMDB_API_KEY` in `.env`.
- **TMDB Connection Timeout (especially on Jio India):** Some Indian ISPs sinkhole `api.themoviedb.org` via default DNS (`49.44.79.236`), causing `ConnectTimeoutError`. Switch your Windows DNS to Cloudflare (`1.1.1.1`) or Google (`8.8.8.8`), or use another Wi-Fi/hotspot, then click **Refresh data** in the sidebar or run `python -m src.data_builder`.
- **Network / Timeout errors:** TMDB occasionally throttles burst requests; wait 10 seconds and click **Refresh data** in the sidebar or **About & ML stats** page.
- **Empty database:** Ensure `.env` has a valid key, then click **Build Kannada Movie Dataset from TMDB** on the welcome screen or run `python -m src.data_builder`.
