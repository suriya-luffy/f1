"""
AI Composer stub.

If OPENAI_API_KEY is present in config.py, this will call OpenAI's API to create a short text "composition"
that describes a mood loop. It will NOT create audio itself (that requires audio model or synthesis library).
This module provides a placeholder `compose_mood_loop(mood, length_sec)` which returns a dict with metadata
and a pretend 'audio' filename (you can later connect it to TTS/Audio model).
"""
import importlib
def compose_mood_loop(mood, length_seconds=30):
    # Try to use OpenAI if available
    try:
        config = importlib.import_module("config")
        key = getattr(config, "OPENAI_API_KEY", None)
    except Exception:
        key = None
    if not key:
        # return a simple placeholder composition
        return {
            "mood": mood,
            "length_seconds": length_seconds,
            "description": f"A {length_seconds}s mood loop for {mood}. (demo, no audio generated)",
            "audio_file": None
        }
    # If key exists, attempt to call OpenAI's ChatCompletion to get a composition plan
    try:
        import openai
        openai.api_key = key
        prompt = f"Produce a short musical composition plan for a {length_seconds} second loop expressing the mood: {mood}. Include instruments, tempo (BPM), and a short 1-sentence lyric hook."
        resp = openai.ChatCompletion.create(model="gpt-4o-mini", messages=[{"role":"user","content":prompt}], max_tokens=250)
        text = resp["choices"][0]["message"]["content"].strip()
        return {
            "mood": mood,
            "length_seconds": length_seconds,
            "description": text,
            "audio_file": None
        }
    except Exception as e:
        return {
            "mood": mood,
            "length_seconds": length_seconds,
            "description": f"(openai error) {str(e)}",
            "audio_file": None
        }
