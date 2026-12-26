# KannadaFlix AI — Technical Viva Notes

A concise, exam-ready guide explaining the architecture, ML math, database design, image similarity, and 20 viva Q&As.

---

## 1. System Architecture
KannadaFlix AI follows a modular 4-layer architecture:
- **Ingestion Layer (`src/tmdb_client.py`, `src/data_builder.py`):** Authenticates with TMDB (v3 `api_key` or v4 Bearer token), discovers Kannada films (`with_original_language=kn`), fetches credits/keywords/videos, and caches poster thumbnails locally.
- **Storage Layer (`src/database.py`, `data/kannadaflix.db`):** SQLite database storing movies, watchlist status, user star ratings, favorite genres, and sync timestamps using parameterized SQL queries.
- **Intelligence Layer (`src/recommender.py`, `src/mood.py`, `src/poster_search.py`, `src/personalization.py`, `src/search.py`):** Classical ML (TF-IDF + Cosine Similarity), mood scoring, perceptual image hashing + color/layout matching, fuzzy search, and user personalization.
- **Presentation Layer (`app.py`, `views/`, `src/ui_components.py`, `assets/style.css`):** Dark-themed Streamlit multi-page web UI using `st.navigation`, `st.cache_data`, and `st.cache_resource`.

---

## 2. Data Flow Diagram (Text)
```text
[TMDB API (with_original_language=kn)]
        │  (/discover/movie + /movie/{id}?append_to_response=credits,keywords,videos)
        ▼
[src/data_builder.py] ──► Downloads w342 thumbnails ──► [data/posters/*.jpg]
        │                                                       │
        ▼                                                       ▼
[SQLite: kannadaflix.db]                             [src/poster_search.py]
  (movies, watchlist, ratings,                        (dHash + RGB Hist + Layout)
   preferences, metadata)                                       │
        │                                                       ▼
        ▼                                            [data/poster_index.npz]
[src/recommender.py]
  (Weighted Movie Soup -> TF-IDF -> Cosine Similarity Matrix)
        │
        ├──► [data/recommender_artifacts.joblib]
        ├──► Movie Detail: Kannada Movie DNA + Overlap Explanations
        ├──► Mood Finder: Genre + Keyword + TF-IDF Mood Query
        └──► For You: 0.60*TasteSim + 0.25*FavGenres + 0.15*TMDBRating
        │
        ▼
[Streamlit UI (app.py + views/)]
```

---

## 3. How TF-IDF Works
**TF-IDF** stands for **Term Frequency – Inverse Document Frequency**. It converts text ("movie soup") into numerical vectors where distinctive words get higher weights than common words:
- **Term Frequency (TF):** How often a term $t$ appears in movie $d$. With `sublinear_tf=True`, Scikit-learn uses $1 + \log(\text{tf})$ so repeated words grow logarithmically rather than linearly.
- **Inverse Document Frequency (IDF):** Penalizes words appearing in almost every movie (like "story" or "film"):
  $$\text{IDF}(t) = \log\left(\frac{1 + N}{1 + \text{df}(t)}\right) + 1$$
  where $N$ is total movies and $\text{df}(t)$ is the number of movies containing $t$.
- **Token Normalization:** Names like `"Puneeth Rajkumar"` are collapsed to `"puneethrajkumar"` so `"Puneeth"` and `"Rajkumar"` are treated as one unique actor identity instead of colliding with other actors named Rajkumar.
- **Bigrams (`ngram_range=(1, 2)`):** Captures both single words (`"revenge"`) and two-word phrases (`"serial killer"`).

---

## 4. How Cosine Similarity Works
Cosine similarity measures the cosine of the angle $\theta$ between two movie TF-IDF vectors $\mathbf{A}$ and $\mathbf{B}$:
$$\text{similarity}(\mathbf{A}, \mathbf{B}) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\| \, \|\mathbf{B}\|}$$
- Range for non-negative TF-IDF vectors: **$0.0$** (no shared terms) to **$1.0$** (identical profile).
- Because it measures **angle** rather than Euclidean distance, a movie with a long overview is fairly compared with a movie that has a shorter overview.

---

## 5. Why Content-Based Filtering?
- **No multi-user matrix needed:** Collaborative filtering requires thousands of users rating Kannada movies (cold-start failure for a local/regional app).
- **Works immediately:** Every new Kannada movie added from TMDB can be recommended right away based on its genres, cast, director, keywords, and overview.
- **Explainable:** We can trace recommendations directly back to shared genres, cast, director, and keywords.

---

## 6. Kannada Movie DNA & Explanation Logic
- **Movie DNA:** Displays the movie's real genres, director, lead cast, TMDB keywords, and the top highest-weighted TF-IDF terms (excluding collapsed person/genre tokens) from its feature vector.
- **Factual Overlap Explanation:** Given source movie $S$ and recommended movie $T$:
  1. Compute exact set intersections for `genres`, `director`, `cast`, and `keywords`.
  2. Multiply their TF-IDF vectors element-wise ($\mathbf{v}_S \odot \mathbf{v}_T$) to extract the highest-contributing shared theme words.
  3. Construct a natural-language sentence **strictly from non-empty overlaps** (or state `"similar storyline themes"` when only overview text overlaps). Nothing is fabricated.

---

## 7. How Poster Image Similarity Works & Its Limitations
Each poster thumbnail is converted using **Pillow + NumPy** (no GPU / deep learning) into three normalized features:
1. **64-bit dHash (weight 0.50):** Resize to $9 \times 8$ grayscale and compare adjacent horizontal pixels (`left > right`). Similarity = $1 - \text{HammingDistance}/64$. Captures layout edges and brightness gradients.
2. **8×8×8 RGB Color Histogram (weight 0.30):** 512-bin color distribution, L2-normalized and compared via cosine similarity. Captures color palette/mood.
3. **8×8 Spatial Layout (weight 0.20):** Zero-mean normalized $8 \times 8$ grayscale luminance grid compared via cosine similarity.

**Limitations:**
- Sensitive to heavy cropping, extreme rotation, screenshots with black bars, or posters with completely different color grading.
- It is **visual similarity**, not OCR (text reading) or face recognition, which is why the UI labels results honestly as `"Likely match"` ($\ge 78\%$) or `"Visually similar posters"`.

---

## 8. Personalization Formula
For every unseen movie $m$ (not marked watched or already rated):
$$\text{Score}(m) = 0.60 \cdot S_{\text{taste}}(m) + 0.25 \cdot G_{\text{fav}}(m) + 0.15 \cdot R_{\text{TMDB}}(m)$$
- $S_{\text{taste}}(m)$: Weighted average cosine similarity between $m$ and all movies the user rated $\ge 4/5$, weighted by the user's star rating.
- $G_{\text{fav}}(m)$: Fraction of the user's selected favorite genres present in $m$.
- $R_{\text{TMDB}}(m)$: Normalized TMDB vote average (`vote_average / 10`).
- **Cold-start fallback:** If the user hasn't rated any movie $\ge 4\star$, the system ranks by favorite genres + TMDB popularity/rating and advises the user to rate a few movies.

---

## 9. SQLite Database Schema
1. **`movies`**: `id (PK)`, `title`, `original_title`, `release_date`, `year`, `genres (JSON)`, `vote_average`, `vote_count`, `popularity`, `overview`, `runtime`, `tagline`, `poster_path`, `backdrop_path`, `local_poster_path`, `director`, `cast_json`, `keywords_json`, `trailer_key`, `has_complete_meta`, `updated_at`.
2. **`watchlist`**: `movie_id (UNIQUE, FK)`, `status ('to_watch'|'watched')`, `added_at`, `watched_at`.
3. **`ratings`**: `movie_id (UNIQUE, FK)`, `rating (1..5)`, `rated_at`.
4. **`preferences`**: `pref_key (PK)`, `pref_value (JSON)`, `updated_at`.
5. **`metadata`**: `meta_key (PK)`, `meta_value` (stores `last_updated`).

---

## 10. Limitations & Future Scope
- **TMDB Coverage:** Older or regional Kannada films sometimes lack overviews, keywords, or posters on TMDB (`has_complete_meta` filters incomplete entries out cleanly).
- **Single-user local DB:** Designed for a local student demo; multi-user cloud deployment would replace SQLite with PostgreSQL + user auth.
- **Future Scope:** Hybrid collaborative filtering once multi-user ratings exist, multilingual Kannada Unicode embeddings (`IndicBERT` on server), and OCR title extraction on uploaded posters.

---

## 11. 20 Likely Viva Questions & Short Answers

1. **Q: Why did you choose Content-Based Filtering instead of Collaborative Filtering?**  
   **A:** Collaborative filtering needs ratings from many users and suffers from cold-start when few ratings exist. Content-based filtering works immediately from movie metadata (genres, cast, director, keywords, plot).

2. **Q: Why do you collapse actor and director names like `"Puneeth Rajkumar"` into `"puneethrajkumar"`?**  
   **A:** If left as separate words, `"Rajkumar"` would falsely match other actors like Dr. Rajkumar or Shiva Rajkumar, or common first names would collide. Collapsing preserves the exact person as one unique token.

3. **Q: What does `sublinear_tf=True` do in `TfidfVectorizer`?**  
   **A:** It replaces raw term count $\text{tf}$ with $1 + \log(\text{tf})$ so repeating a word many times in a long overview doesn't overpower other terms.

4. **Q: Why use Cosine Similarity instead of Euclidean Distance?**  
   **A:** Cosine similarity measures the angle between vectors regardless of document length, making short and long overviews fairly comparable.

5. **Q: What does `ngram_range=(1, 2)` mean?**  
   **A:** It extracts both unigrams (1-word tokens like `"revenge"`) and bigrams (2-word phrases like `"serial killer"`).

6. **Q: How do you weight genres and directors higher than overview words?**  
   **A:** By repeating normalized genre and director tokens in the "movie soup" using configurable multipliers in `config.py` (`SOUP_WEIGHTS`), which boosts their TF weight before TF-IDF normalization.

7. **Q: What is the Cold-Start problem in your recommender and how do you handle it?**  
   **A:** When a movie has sparse metadata (short overview, missing cast/keywords) or a user hasn't rated any movies yet. The detail page warns when metadata is sparse, and the For You page falls back to favorite genres + TMDB popularity.

8. **Q: How do you evaluate your ML model without user click logs?**  
   **A:** Using **Genre-Overlap Precision@K** (`evaluate_genre_precision_at_k` in `src/recommender.py`), which checks what percentage of top-5 recommended movies share at least one genre with the query movie.

9. **Q: How does `Kannada Movie DNA` prevent fake explanations?**  
   **A:** `explain_similarity()` computes exact intersections of genres, director, cast, keywords, and shared TF-IDF terms. A trait is mentioned only if the intersection is non-empty.

10. **Q: How does the Mood Finder work?**  
    **A:** Each mood in `config.MOOD_CONFIG` defines target genres, excluded genres (e.g., Horror excluded from Feel-good), boost keywords, and a descriptive query vector compared via TF-IDF cosine similarity + a small popularity/rating prior.

11. **Q: Why did you use Pillow + NumPy for poster search instead of ResNet/CNN?**  
    **A:** Deep learning models require PyTorch/TensorFlow and heavy RAM/GPU. dHash + RGB histogram + spatial layout runs in milliseconds on any student CPU using only Pillow and NumPy.

12. **Q: What is dHash (Difference Hash)?**  
    **A:** It resizes an image to $9 \times 8$ grayscale and compares each pixel with its right neighbor (`left > right`), producing a 64-bit fingerprint that is robust to minor scaling and compression.

13. **Q: Why combine dHash with an RGB histogram and 8×8 layout?**  
    **A:** dHash captures edge structure, the 8×8×8 RGB histogram captures color mood/palette, and the 8×8 layout captures overall light/dark composition.

14. **Q: How do you ensure only Kannada movies appear in the app?**  
    **A:** All TMDB `/discover/movie` calls pass `with_original_language=kn`, `/search/movie` filters `original_language == 'kn'`, and `parse_tmdb_movie_details()` enforces `original_language == 'kn'`.

15. **Q: How does your TMDB client handle both v3 API keys and v4 Bearer tokens?**  
    **A:** In `src/tmdb_client.py`, long JWT tokens (`eyJ...` or length > 45) are sent in the `Authorization: Bearer` header, while 32-char v3 keys are sent as the `api_key` query parameter.

16. **Q: Why cache the TMDB data in SQLite instead of calling the API on every page load?**  
    **A:** Caching in SQLite makes the app fast (<100ms), prevents hitting TMDB rate limits (HTTP 429), and lets the app work offline after initial sync.

17. **Q: How do you prevent SQL injection in `database.py`?**  
    **A:** Every SQL query uses parameterized `?` placeholders (`conn.execute(sql, params)`) rather than string formatting.

18. **Q: How do you keep Streamlit fast across page switches?**  
    **A:** Using `@st.cache_data` for DataFrame reads and `@st.cache_resource` for the loaded TF-IDF joblib artifacts and `.npz` poster index, plus saving precomputed artifacts to `data/`.

19. **Q: How does Smart Search handle typos like `"kantra"` or punctuation like `"kgf"`?**  
    **A:** It strips punctuation (`"K.G.F"` → `"kgf"`) for compact substring matching and falls back to `difflib.SequenceMatcher` fuzzy ratio matching when no exact match is found.

20. **Q: What is the difference between `st.cache_data` and `st.cache_resource`?**  
    **A:** `st.cache_data` caches serializable data (DataFrames, dicts) by returning copies; `st.cache_resource` caches shared singleton objects (ML models, matrices, NumPy indices) across reruns without copying.
