# Music Mood Player — Streamlit Demo

This repository contains a demo Streamlit app that showcases UI and placeholder functionality for a music mood player with many features:
- Login / Sign up (local JSON storage)
- Mood selection (emoji UI)
- Upload face image for demo facial emotion detection (placeholder)
- Playlists per mood (Spotify links)
- Profile, history, favorites (basic)
- Placeholders for advanced AI features: AI composer, mood prediction, adaptive playlists, etc.

## Files
- `app.py` — main Streamlit app
- `auth.py` — simple local auth manager (stores users in `data/users.json`)
- `utils.py` — mood and playlist utilities, demo face detection
- `requirements.txt` — dependencies
- `README.md` — this file

## Setup (local)
1. Create a Python environment (recommended):
   ```
   python -m venv venv
   source venv/bin/activate   # or `venv\Scripts\activate` on Windows
   pip install -r requirements.txt
   ```
2. Run app:
   ```
   streamlit run app.py
   ```

## Spotify integration
- This demo includes static playlist links. To integrate Spotify Web API for dynamic playlists, you'll need to:
  - Create a Spotify Developer App and obtain client_id & client_secret.
  - Use `spotipy` or direct OAuth flow to fetch playlists based on mood.
  - Add your credentials to a `config.py` (not included) or environment variables.

## Notes about advanced features
Many requested features (AI composer, facial emotion recognition via ML models, adaptive audio learning, voice analysis, social mood map, etc.) require additional model files, APIs, and backend compute. The codebase is structured so you can add these modules later — functions are intentionally left as stubs with clear names.

If you'd like, I can:
- Wire up Spotify authentication (you'll need to provide client id/secret).
- Add a real facial emotion detector (would require installing a model or `fer`/`deepface`).
- Build a small backend to store user data in a database.


## Spotify Integration (wired)

To enable dynamic playlist search:

1. Copy `config_example.py` to `config.py` and fill `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET`.
2. Install requirements: `pip install -r requirements.txt` (spotipy added).
3. Run the app. The app will attempt to use spotipy client credentials flow to search playlists by mood keyword and fall back to static playlists if credentials or package missing.

Notes: The app uses the client credentials flow (no user login to Spotify) for playlist search. If you want to allow users to open / play tracks inside Spotify you can implement OAuth flows (authorization code) — I can add that on request.


## Advanced features added (stubs & wiring)

### Spotify OAuth (authorization-code)
- `auth_spotify.py` contains helper functions to get Spotify auth URL and exchange code for tokens using `spotipy`.
- Steps:
  1. Set `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, and `REDIRECT_URI` in `config.py`.
  2. Click "Connect to Spotify" in the Streamlit app, open the URL, authorize, and paste the `code` param back into the app to exchange for a token.
  3. The app will store token in `st.session_state.spotify_token` (demo).

### Facial emotion detection (DeepFace / FER)
- `face_detect.py` will attempt to use `deepface` first, then `fer`, falling back to a lightweight heuristic.
- Install one of these for better results:
  - `pip install deepface` (may download models)
  - or `pip install fer mtcnn`

### AI Composer (OpenAI)
- `ai_composer.py` is a stub that will call OpenAI if `OPENAI_API_KEY` is set in `config.py`. It returns a textual composition plan; you can plug-in TTS or audio model to synthesize audio.

## Notes
- These integrations are implemented as optional: the app will continue to run without them, but you'll need to install packages and set keys in `config.py` to enable.
- I kept the security model simple for the demo. For production: use a proper server-side token store, HTTPS redirect URIs, and secure secrets management.
