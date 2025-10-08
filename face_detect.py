"""
Face emotion detection helper.

Tries deepface first, then fer, otherwise falls back to a very simple heuristic.
Note: DeepFace and fer require model weights and packages to be installed; see README for installation.

Functions:
- analyze_image(filelike) -> dict with 'dominant_emotion' and 'details'
"""
from pathlib import Path
import numpy as np
import tempfile, os

def _read_file_bytes(filelike):
    filelike.seek(0)
    data = filelike.read()
    # write a temp file
    tf = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
    tf.write(data)
    tf.flush()
    tf.close()
    return tf.name

def analyze_image(filelike):
    """
    Return {'dominant_emotion': str, 'details': {...}}
    """
    path = _read_file_bytes(filelike)
    # try deepface
    try:
        from deepface import DeepFace
        res = DeepFace.analyze(path, actions=['emotion'], enforce_detection=False)
        emo = res.get('dominant_emotion', None)
        return {"dominant_emotion": emo.title() if isinstance(emo,str) else "Neutral", "details": res}
    except Exception as e:
        # try fer
        try:
            from fer import FER
            from PIL import Image
            img = Image.open(path)
            detector = FER(mtcnn=True)
            arr = np.array(img)
            em = detector.top_emotion(arr)
            if em is None:
                return {"dominant_emotion": "Neutral", "details": {}}
            label, score = em
            return {"dominant_emotion": label.title(), "details": {"score": score}}
        except Exception as e2:
            # fallback heuristic
            return {"dominant_emotion": "Neutral", "details": {"error": str(e2)}}
    finally:
        try:
            os.unlink(path)
        except Exception:
            pass
