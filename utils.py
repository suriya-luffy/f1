import random, json, os
from datetime import datetime
from pathlib import Path

Path("data").mkdir(exist_ok=True)

class MoodManager:
    def __init__(self):
        # basic mood set with emoji, color, description
        self._moods = {
            "Happy": {"emoji":"😊","color":"#FFD97D","desc":"Uplifted and energetic.","q":"happy upbeat pop"},
            "Sad": {"emoji":"😢","color":"#9EC1FF","desc":"Quiet and reflective.","q":"sad mellow ballad"},
            "Angry": {"emoji":"😡","color":"#FF9E9E","desc":"Intense and fiery.","q":"angry intense rock"},
            "Relaxed": {"emoji":"😌","color":"#B8F2E6","desc":"Calm and mellow.","q":"chill ambient lo-fi"},
            "Energetic": {"emoji":"⚡","color":"#FFD1DC","desc":"Ready to move and groove.","q":"energetic dance workout"},
            "Anxious": {"emoji":"😟","color":"#E9D5FF","desc":"On edge, worried.","q":"calm piano ambient"},
            "Romantic": {"emoji":"😍","color":"#FFC8E6","desc":"Feeling love and warmth.","q":"romantic love songs mellow"},
            "Bored": {"emoji":"😐","color":"#E6E6E6","desc":"Need stimulation.","q":"discover new indie eclectic"}
        }
    def list_moods(self):
        return list(self._moods.keys())
    def emoji_for(self, mood):
        return self._moods.get(mood, {}).get("emoji","")
    def color_for(self, mood):
        return self._moods.get(mood, {}).get("color","#FFFFFF")
    def description_for(self, mood):
        return self._moods.get(mood, {}).get("desc","")
    def detect_from_text(self, text):
        if not text:
            return "Neutral"
        txt = text.lower()
        if any(w in txt for w in ["happy","glad","joy","excited","love"]):
            return "Happy"
        if any(w in txt for w in ["sad","down","unhappy","cry"]):
            return "Sad"
        if any(w in txt for w in ["angry","mad","furious","annoyed"]):
            return "Angry"
        if any(w in txt for w in ["tired","relax","calm","chill"]):
            return "Relaxed"
        if any(w in txt for w in ["anx","worried","nervous","scared"]):
            return "Anxious"
        return "Bored"
    def random_mood(self):
        return random.choice(self.list_moods())
    def query_for(self, mood):
        return self._moods.get(mood, {}).get("q", mood)

class PlaylistManager:
    def __init__(self, config_module=None):
        # demo playlists fallback
        self.static_map = {
            "Happy": [{"name":"Happy Vibes - Demo","desc":"Upbeat tracks to boost mood","spotify_url":"https://open.spotify.com/playlist/37i9dQZF1DXdPec7aLTmlC"}],
            "Sad": [{"name":"Sad Songs - Demo","desc":"Melancholic tunes","spotify_url":"https://open.spotify.com/playlist/37i9dQZF1DWVrtsSlLKzro"}],
            "Angry":[{"name":"Angry Energy","desc":"High intensity tracks","spotify_url":"https://open.spotify.com/playlist/37i9dQZF1DX3Ogo9pFvBkY"}],
            "Relaxed":[{"name":"Chill Hits","desc":"Relaxing ambient & lo-fi","spotify_url":"https://open.spotify.com/playlist/37i9dQZF1DX4sWSpwq3LiO"}],
            "Energetic":[{"name":"Workout Beats","desc":"Pump-up tracks","spotify_url":"https://open.spotify.com/playlist/37i9dQZF1DWXLeA8Omikj7"}],
            "Anxious":[{"name":"Calm Focus","desc":"Soothing tracks","spotify_url":"https://open.spotify.com/playlist/37i9dQZF1DX3Ogo9pFvBkY"}],
            "Romantic":[{"name":"Love Songs","desc":"Romantic playlist","spotify_url":"https://open.spotify.com/playlist/37i9dQZF1DX50QitC6Oqtn"}],
            "Bored":[{"name":"Fresh Finds","desc":"Discover new music","spotify_url":"https://open.spotify.com/playlist/37i9dQZF1DX4WYpdgoIcn6"}]
        }
        self.config_module = config_module
        # lazy import spotipy when needed
        self.sp = None

    def _init_spotify(self):
        # Try to lazily initialize spotipy.Spotify client if credentials available
        if self.sp is not None:
            return True
        try:
            import spotipy
            from spotipy.oauth2 import SpotifyClientCredentials
            # load config if provided
            cfg = self.config_module
            client_id = getattr(cfg, "SPOTIFY_CLIENT_ID", None)
            client_secret = getattr(cfg, "SPOTIFY_CLIENT_SECRET", None)
            if client_id and client_secret:
                auth = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
                self.sp = spotipy.Spotify(client_credentials_manager=auth)
                return True
        except Exception as e:
            # missing packages or config, will fallback to static
            print("Spotify init failed:", str(e))
        return False

    def get_playlists_for_mood(self, mood):
        # If spotipy available and config provided, search Spotify for playlists that match mood query.
        if self._init_spotify():
            try:
                q = MoodManager().query_for(mood)
                res = self.sp.search(q=q, type="playlist", limit=6)
                playlists = []
                for item in res.get("playlists", {}).get("items", []):
                    playlists.append({
                        "name": item.get("name"),
                        "desc": item.get("description"),
                        "spotify_url": item.get("external_urls", {}).get("spotify")
                    })
                if playlists:
                    return playlists
            except Exception as e:
                print("Spotify search error:", e)
        # fallback static
        return self.static_map.get(mood, [])

# Simple placeholder for facial emotion detection.
def fake_face_emotion_detect(filelike):
    # demo: look at filename hint or random fallback
    name = getattr(filelike, "name", "") or ""
    name = name.lower()
    if "happy" in name: return "Happy"
    if "sad" in name: return "Sad"
    if "angry" in name: return "Angry"
    # else random
    return random.choice(list(MoodManager().list_moods()))

def save_user_history(username, mood):
    path = "data/users.json"
    if not os.path.exists(path):
        return
    with open(path,"r") as f:
        d = json.load(f)
    if username in d:
        d[username].setdefault("history", []).append(mood)
        # limit history length
        d[username]["history"] = d[username]["history"][-500:]
        with open(path,"w") as f:
            json.dump(d,f, indent=2)
