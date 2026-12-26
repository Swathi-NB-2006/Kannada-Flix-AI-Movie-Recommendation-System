"""
KannadaFlix AI — Smart Kannada Movie Discovery and Recommendation System.
Main Streamlit entry point.
"""

from __future__ import annotations

import importlib
import inspect

import streamlit as st

import config
from src import database, ui_components as ui

if not hasattr(ui, "render_html"):
    ui = importlib.reload(ui)

st.set_page_config(
    page_title=f"{config.APP_NAME} — Kannada Cinema AI",
    page_icon=":material/movie:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Ensure SQLite tables exist before any page runs
database.init_db()
ui.init_session_state()
ui.inject_global_css()

# Check if st.Page supports visibility="hidden" (Streamlit 1.5x+); CSS also hides it on older versions
_PAGE_SUPPORTS_VISIBILITY = "visibility" in inspect.signature(st.Page).parameters
_DETAIL_VIS_KW = {"visibility": "hidden"} if _PAGE_SUPPORTS_VISIBILITY else {}

pages = {
    "home": st.Page(
        "views/home.py",
        title="Home",
        icon=":material/home:",
        default=True,
    ),
    "search": st.Page(
        "views/search.py",
        title="Search",
        icon=":material/search:",
    ),
    "detail": st.Page(
        "views/movie_detail.py",
        title="Movie detail",
        icon=":material/movie_info:",
        **_DETAIL_VIS_KW,
    ),
    "mood": st.Page(
        "views/mood_finder.py",
        title="Mood finder",
        icon=":material/mood:",
    ),
    "poster": st.Page(
        "views/poster_discovery.py",
        title="Poster discovery",
        icon=":material/image_search:",
    ),
    "for_you": st.Page(
        "views/for_you.py",
        title="For you",
        icon=":material/recommend:",
    ),
    "watchlist": st.Page(
        "views/watchlist.py",
        title="Watchlist",
        icon=":material/bookmarks:",
    ),
    "about": st.Page(
        "views/about.py",
        title="About & ML stats",
        icon=":material/info:",
    ),
}
st.session_state["_pages"] = pages

with st.sidebar:
    ui.render_html(
        """
        <div class="kf-brand-box">
            <div class="kf-brand-title">Kannada<span class="kf-brand-accent">Flix</span> AI</div>
            <div class="kf-brand-sub">Kannada Cinema Discovery</div>
        </div>
        """
    )

current_page = st.navigation(list(pages.values()), position="sidebar")

with st.sidebar:
    meta = ui.load_dataset_meta()
    ui.render_html(
        f"""
        <div class="kf-sidebar-meta">
            <div><strong>{meta['count']}</strong> Kannada films</div>
            <div class="kf-sidebar-updated">Updated {meta['last_updated']}</div>
        </div>
        """
    )
    api_key = config.get_tmdb_api_key()
    if api_key and "your_tmdb" not in api_key.lower():
        if st.button(
            "Refresh data",
            key="sidebar_refresh_btn",
            icon=":material/refresh:",
            **ui.BTN_STRETCH,
        ):
            st.session_state["_trigger_sidebar_sync"] = True

    if st.session_state.pop("_trigger_sidebar_sync", False):
        ui.run_dataset_sync_ui(api_key)

current_page.run()
