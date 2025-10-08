"""
Spotify OAuth helper for Streamlit.

Usage:
- Copy config_example.py -> config.py and set SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, REDIRECT_URI.
- In Streamlit, call `auth_url = get_auth_url()` and open in browser.
- After redirect, the redirect URL will contain `code` parameter; paste that into the app or set up a small local server to capture it.
- Then call `get_token(code)` to exchange for token and store it in session_state.

This helper uses spotipy.SpotifyOAuth and requires `spotipy` installed.
"""
import os
try:
    import spotipy
    from spotipy.oauth2 import SpotifyOAuth
except Exception:
    spotipy = None
    SpotifyOAuth = None

def get_oauth(config):
    if SpotifyOAuth is None or config is None:
        return None
    client_id = getattr(config, "SPOTIFY_CLIENT_ID", None)
    client_secret = getattr(config, "SPOTIFY_CLIENT_SECRET", None)
    redirect = getattr(config, "REDIRECT_URI", None)
    if not (client_id and client_secret and redirect):
        return None
    scope = "user-read-private playlist-read-private playlist-modify-private playlist-modify-public"
    return SpotifyOAuth(client_id=client_id, client_secret=client_secret, redirect_uri=redirect, scope=scope)

def get_auth_url(config):
    oauth = get_oauth(config)
    if oauth is None:
        return None
    return oauth.get_authorize_url()

def get_token(config, code):
    oauth = get_oauth(config)
    if oauth is None:
        return None
    token_info = oauth.get_access_token(code, as_dict=True)
    return token_info
