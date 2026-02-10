# app.py - CyberSentinel (Phishing + Cyberbullying + Vaibhav UI)
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pickle, json, numpy as np, os, math

# ---------------- PATHS ----------------
APP_ROOT = os.path.dirname(__file__)
PICKLE_DIR = os.path.join(APP_ROOT, "pickle")

PHISH_MODEL_PATH = os.path.join(PICKLE_DIR, "model.pkl")
PHISH_FEATURES_PATH = os.path.join(PICKLE_DIR, "feature_cols.json")

CYBER_MODEL_PATH = os.path.join(PICKLE_DIR, "LinearSVCTuned_fixed.pkl")
CYBER_VOCAB_PATH = os.path.join(PICKLE_DIR, "tfidfvectorizer_fixed.pkl")

# ---------------- APP ----------------
app = FastAPI(title="CyberSentinel - Phishing + Cyberbullying Detector")

# STATIC FILES (CSS, JS)
app.mount("/static", StaticFiles(directory=os.path.join(APP_ROOT, "static")), name="static")

# TEMPLATES
templates = Jinja2Templates(directory=os.path.join(APP_ROOT, "templates"))

# CORS Middleware (important!)
from starlette.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- UI ROUTE ----------------
@app.get("/ui")
def ui(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# ---------------- MODELS LOAD ----------------
if not os.path.exists(PHISH_MODEL_PATH) or not os.path.exists(PHISH_FEATURES_PATH):
    raise RuntimeError("Phishing model files missing. Put model.pkl and feature_cols.json in pickle/")

phishing_model = pickle.load(open(PHISH_MODEL_PATH, "rb"))
feature_order = json.load(open(PHISH_FEATURES_PATH, "r"))

if not os.path.exists(CYBER_MODEL_PATH) or not os.path.exists(CYBER_VOCAB_PATH):
    raise RuntimeError("Cyberbullying model files missing. Put tfidfvectorizer_fixed.pkl and LinearSVCTuned_fixed.pkl in pickle/")

cyber_vectorizer = pickle.load(open(CYBER_VOCAB_PATH, "rb"))   # TfidfVectorizer
cyber_model = pickle.load(open(CYBER_MODEL_PATH, "rb"))        # LinearSVC (or tuned)

# ---------------- feature extractor ----------------
from feature_extractor import FeatureExtraction

# ---------------- Schemas ----------------
class URLInput(BaseModel):
    url: str

class CyberInput(BaseModel):
    text: str

# ---------------- Notebook route (optional) ----------------
NOTEBOOK_PATH = os.path.join(APP_ROOT, "notebook", "Cyber Bulling Detection Using Python.ipynb")
# (If you have different path, adjust NOTEBOOK_PATH or remove this route.)
@app.get("/notebook")
def notebook():
    if os.path.exists(NOTEBOOK_PATH):
        return FileResponse(NOTEBOOK_PATH, media_type="application/octet-stream", filename=os.path.basename(NOTEBOOK_PATH))
    raise HTTPException(status_code=404, detail="Notebook not found on server")

# ---------------- Helper: convert decision score -> probability ----------------
def score_to_prob(score):
    # numeric -> 0..1 via sigmoid
    try:
        s = float(score)
        # use sigmoid to squash; to make it slightly softer for large magnitudes, apply no scaling
        prob = 1.0 / (1.0 + math.exp(-s))
        return float(max(0.0, min(1.0, prob)))
    except:
        return 0.0

def predict_confidence(model, X):
    """Return (pred, confidence) where confidence is probability of predicted class."""
    pred = model.predict(X)[0]
    # If predict_proba available -> get probability of predicted class
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(X)[0]          # array of probs
        # For binary classification, classes_ gives order
        if hasattr(model, "classes_"):
            classes = list(model.classes_)
            try:
                idx = classes.index(pred)
                return int(pred), float(probs[idx])
            except ValueError:
                # fallback: take max prob
                return int(pred), float(float(probs.max()))
        else:
            return int(pred), float(float(probs.max()))
    # Else if decision_function available -> use sigmoid on score(s)
    elif hasattr(model, "decision_function"):
        scores = model.decision_function(X)
        # If multiclass, pick predicted class score by index
        if isinstance(scores, np.ndarray):
            if scores.ndim == 1:
                prob = score_to_prob(scores[0])
                # Map to predicted class confidence
                return int(pred), prob
            else:
                # multiclass: convert score vector to probabilities via softmax-like conversion
                exps = np.exp(scores - np.max(scores))
                probs = exps / exps.sum(axis=1, keepdims=True)
                # find predicted class index
                classes = getattr(model, "classes_", list(range(probs.shape[1])))
                try:
                    idx = list(classes).index(pred)
                    return int(pred), float(probs[0, idx])
                except Exception:
                    return int(pred), float(probs.max())
        else:
            return int(pred), float(score_to_prob(scores))
    else:
        # No probability/distance available -> fallback: confidence 0.5
        return int(pred), 0.5

# ---------------- API root ----------------
@app.get("/")
def home():
    return {"status": "ok", "ui": "/ui", "notebook": "/notebook"}

# ---------------- Predict URL (phishing) ----------------
@app.post("/predict_url")
def predict_url(payload: URLInput):
    try:
        url = payload.url.strip()

        # 1) basic validation
        if "." not in url:
            return {
                "url": url,
                "prediction": 0,
                "label": "phishing",
                "confidence": 0.0,
                "reason": "Invalid or malformed URL"
            }

        if "://" not in url:
            url = "http://" + url

        # 2) feature extraction
        extractor = FeatureExtraction(url)
        values = extractor.getFeaturesList()

        if len(values) != len(feature_order):
            raise HTTPException(
                status_code=500,
                detail=f"Model expects {len(feature_order)} features but extractor returned {len(values)}"
            )

        X = np.array(values).reshape(1, -1)

        # 3) prediction + confidence
        pred, conf = predict_confidence(phishing_model, X)

        return {
            "url": url,
            "prediction": int(pred),
            "label": "legitimate" if int(pred) == 1 else "phishing",
            "confidence": float(conf),
            "features_used": values
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------- Predict cyberbullying ----------------
@app.post("/predict_cyberbullying")
async def predict_cyberbullying(request: Request):
    try:
        # Try JSON first
        try:
            data = await request.json()
            text = data.get("text", None)
        except:
            text = None

        # Try form POST
        if text is None:
            form = await request.form()
            text = form.get("text", None)

        # Try raw body
        if text is None:
            raw = await request.body()
            text = raw.decode("utf-8").strip()

        if not text:
            raise HTTPException(status_code=400, detail="No text provided.")

        # Vectorize & predict with confidence
        X = cyber_vectorizer.transform([text])
        pred, conf = predict_confidence(cyber_model, X)
        label = "bullying" if pred == -1 else "non-bullying"

        return {
            "text": text,
            "prediction": int(pred),
            "label": label,
            "confidence": float(conf)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
