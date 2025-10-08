import json, os, hashlib
from pathlib import Path
from datetime import datetime

DATA_FILE = "data/users.json"
Path("data").mkdir(exist_ok=True)

def _load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE,"r") as f:
            return json.load(f)
    return {}

def _save(d):
    with open(DATA_FILE,"w") as f:
        json.dump(d,f, indent=2)

def _hash(p):
    return hashlib.sha256(p.encode()).hexdigest()

class AuthManager:
    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self._ensure()
    def _ensure(self):
        if not os.path.exists(self.data_file):
            with open(self.data_file,"w") as f:
                json.dump({}, f)
    def create_user(self, username, password):
        d = _load()
        if not username:
            return False, "Username required"
        if username in d:
            return False, "User exists"
        d[username] = {
            "password": _hash(password) if password else "",
            "profile": {"display_name": username, "pic": None},
            "history": [],
            "favorites": []
        }
        _save(d)
        return True, "User created. Please login."
    def login(self, username, password):
        d = _load()
        if username not in d:
            return False, "No such user"
        if d[username]["password"] != _hash(password):
            return False, "Invalid password"
        return True, "OK"
    def get_profile(self, username):
        d = _load()
        return d.get(username, {}).get("profile", {})
    def save_profile_pic(self, username, filelike):
        # save to data/avatars/{username}.png
        Path("data/avatars").mkdir(parents=True, exist_ok=True)
        ext = filelike.type.split("/")[-1] if hasattr(filelike, "type") else "png"
        path = f"data/avatars/{username}.{ext}"
        with open(path, "wb") as f:
            f.write(filelike.getbuffer())
        d = _load()
        if username in d:
            d[username]["profile"]["pic"] = path
            _save(d)
    def update_profile(self, username, profile_dict):
        d = _load()
        if username in d:
            d[username]["profile"].update(profile_dict)
            _save(d)
    def get_history(self, username):
        d = _load()
        return d.get(username, {}).get("history", [])
