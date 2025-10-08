import streamlit as st
from auth import AuthManager
from utils import MoodManager, PlaylistManager, fake_face_emotion_detect, save_user_history
import importlib, time, os

st.set_page_config(page_title="Mood Music Player", layout="wide")

# Load config if present
config = None
try:
    config = importlib.import_module('config')
except Exception:
    config = None

AUTH = AuthManager(data_file="data/users.json")
MOODS = MoodManager()
PLAY = PlaylistManager(config_module=config)

def main_dashboard(username):
    st.sidebar.markdown(f"**Logged in:** {username}")
    if st.sidebar.button("Logout"):
        st.session_state.pop("user", None)
        st.experimental_rerun()

    st.title("Mood Dashboard 🎵")
    st.markdown("Choose a mood or use facial detection to get mood-based playlists. Playlists open in Spotify (web/app).")

    tabs = st.tabs(["Detect (Face)","Select Mood","History & Favorites","Settings"])
    detected_mood = None

    with tabs[0]:
        st.subheader("Detect mood from face (upload image)")
        img = st.file_uploader("Upload a selfie for facial emotion detection", type=["png","jpg","jpeg"], key="face_upload")
        if img is not None:
            with st.spinner("Analyzing..."):
                time.sleep(1.0)
                try:
                    import face_detect
                    res = face_detect.analyze_image(img)
                    detected_mood = res.get("dominant_emotion", "Neutral")
                except Exception:
                    detected_mood = fake_face_emotion_detect(img)
                st.success(f"Detected: {detected_mood}")
                st.image(img, width=200)
                if st.checkbox("Detected wrong? choose manually"):
                    detected_mood = st.selectbox(
                        "Pick correct mood",
                        MOODS.list_moods(),
                        format_func=lambda m: f"{MOODS.emoji_for(m)}  {m}"
                    )

    with tabs[1]:
        st.subheader("Select mood manually")
        cols = st.columns(4)
        moods = MOODS.list_moods()
        for i, m in enumerate(moods):
            col = cols[i % len(cols)]
            if col.button(f"{MOODS.emoji_for(m)}\n{m}", key=f"m_{m}"):
                detected_mood = m

        st.markdown("---")
        txt = st.text_input("Or describe how you feel (text)")
        if st.button("Detect from text", key="txt_detect"):
            detected_mood = MOODS.detect_from_text(txt)
            st.info(f"Detected from text: {detected_mood}")

    with tabs[2]:
        st.subheader("History & Favorites")
        h = AUTH.get_history(username)
        st.write("Recent moods:", h[-20:])
        if st.button("Clear history"):
            try:
                import json
                with open("data/users.json","r") as f:
                    dd = json.load(f)
                if username in dd:
                    dd[username]["history"] = []
                    with open("data/users.json","w") as f:
                        json.dump(dd,f, indent=2)
                st.success("History cleared (demo).")
            except Exception as e:
                st.error("Could not clear: "+str(e))

    with tabs[3]:
        st.subheader("Settings")
        st.text_input("Display name", value=AUTH.get_profile(username).get("display_name",""), key="set_display")
        if st.button("Save settings"):
            AUTH.update_profile(username, {"display_name": st.session_state.get("set_display","")})
            st.success("Saved")

    if detected_mood:
        st.markdown("---")
        st.markdown(f"## {MOODS.emoji_for(detected_mood)}  **{detected_mood}**")
        st.markdown(MOODS.description_for(detected_mood))
        save_user_history(username, detected_mood)
        playlists = PLAY.get_playlists_for_mood(detected_mood)
        if not playlists:
            st.info("No playlists found for this mood (demo).")
        else:
            st.subheader("Playlists")
            for p in playlists:
                cols = st.columns([1,4,1])
                with cols[0]:
                    st.image(p.get("spotify_image","https://via.placeholder.com/80"), width=80)
                with cols[1]:
                    st.markdown(f"**{p.get('name')}**")
                    if p.get("desc"):
                        st.caption(p.get("desc"))
                with cols[2]:
                    url = p.get("spotify_url")
                    if url and st.button("Open in Spotify", key=f"open_{p.get('name')}"):
                        st.markdown(f"[▶️ Open in Spotify]({url})", unsafe_allow_html=True)
    else:
        st.info("No mood selected yet. Use face detect or choose a mood.")

with st.sidebar:
    st.title("Mood Music Player")
    if "user" not in st.session_state:
        choice = st.radio("Account", ("Login","Sign up"))
        if choice=="Sign up":
            st.subheader("Create account")
            new_user = st.text_input("Username", key="su_user")
            new_pass = st.text_input("Password", type="password", key="su_pwd")
            if st.button("Create account", key="create"):
                ok,msg = AUTH.create_user(new_user,new_pass)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
        else:
            st.subheader("Login")
            user = st.text_input("Username", key="li_user")
            pwd = st.text_input("Password", type="password", key="li_pwd")
            if st.button("Login", key="login_btn"):
                ok,msg = AUTH.login(user,pwd)
                if ok:
                    st.session_state.user = user
                    st.experimental_rerun()
                else:
                    st.error(msg)
    else:
        st.markdown(f"**Logged in:** {st.session_state.user}")
        if st.button("Go to Dashboard"):
            main_dashboard(st.session_state.user)
        if st.button("Logout"):
            st.session_state.pop("user")
            st.experimental_rerun()

if "user" in st.session_state:
    main_dashboard(st.session_state.user)
else:
    st.title("Welcome to Mood Music Player Demo")
    st.write("Please login or sign up from the sidebar to continue.")