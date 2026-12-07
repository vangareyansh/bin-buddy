"""Bin Buddy (OpenRouter + NVIDIA Nemotron 3.5 Super VL).
The AI only IDENTIFIES the object. Bin Buddy's fixed rules choose the bin."""
from flask import Flask, request, jsonify, send_from_directory
import os, re, json, time
import requests

app = Flask(__name__, static_folder=".", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "nvidia/nemotron-3.5-super-vl:free"
MIN_INTERVAL = 2.0  # seconds between scans per visitor (server-side guard)
_last_call = {}

# ---- Fixed sorting rules: category -> (bin, note) ---------------------------
BLUE_DRY = "Dry recyclable. Blue bin. Local collection rules may vary."
RULES = {
    "food_scrap":   ("green", "Food scraps and wet waste go in the Green bin."),
    "food_wrapper": ("blue",  "Food wrappers go in the Blue bin. Local collection rules may vary."),
    "food_box":     ("blue",  "Food boxes and cartons go in the Blue bin. Local collection rules may vary."),
    "foam":         ("blue",  "Clean foam packaging goes in the Blue bin."),
    "paper":        ("blue",  BLUE_DRY),
    "cardboard":    ("blue",  BLUE_DRY),
    "metal":        ("blue",  BLUE_DRY),
    "glass":        ("blue",  BLUE_DRY),
    "plastic":      ("blue",  BLUE_DRY),
    "ewaste":       ("grey",  "Grey / separate e-waste collection. Keep it out of regular recycling and household trash."),
    "battery":      ("grey",  "Grey / separate e-waste or hazardous-waste collection. Do not put in ordinary household trash."),
    "other":        ("grey",  "General waste goes in the Grey bin."),
    "unknown":      ("unknown", "Could not identify an item. Centre one item, move closer and tap Scan now."),
}
LABELS = {"green": "Green bin", "blue": "Blue bin", "grey": "Grey bin", "unknown": "Not identified"}

# Name-based overrides: if the object NAME clearly says what it is, the rule wins.
KEYWORDS = [
    ("food_wrapper", r"wrapper|packet|sachet|pouch|kit ?kat|candy|chocolate bar|snack bag|chip bag|crisp"),
    ("food_box",     r"pizza box|cereal box|takeaway|take-away|food box|food carton|noodle box|fries box"),
    ("foam",         r"foam|thermocol|styrofoam|polystyrene"),
    ("battery",      r"batter(y|ies)|power bank"),
    ("ewaste",       r"phone|charger|cable|bulb|laptop|earphone|headphone|remote|electronic|circuit|adapter|mouse|keyboard"),
    ("food_scrap",   r"peel|scrap|leftover|core\b|banana|apple|orange|fruit|vegetable|food waste|rice|bread|eggshell|tea bag|coffee ground"),
]

PROMPT = (
    "Identify the single most prominent item in the photo. Reply ONLY with JSON: "
    '{"object":"2-4 word name","category":"<one of: food_scrap, food_wrapper, food_box, foam, '
    "paper, cardboard, metal, glass, plastic, ewaste, battery, other, unknown>\"}. "
    "food_scrap=edible food, peels, leftovers. food_wrapper=any snack, candy, chocolate, chips or biscuit "
    "wrapper, packet, sachet or pouch. food_box=food carton or box. foam=thermocol or styrofoam. "
    "ewaste=phone, charger, cable, bulb, electronics. other=any other identifiable item. "
    "unknown=no clear item. Never comment on materials."
)


def extract_json(text):
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    m = re.search(r"\{.*?\}", text, flags=re.S)
    if not m:
        raise ValueError("no json")
    return json.loads(m.group(0))


def apply_rules(raw):
    name = str(raw.get("object", "Unidentified item")).strip()[:60] or "Unidentified item"
    category = str(raw.get("category", "unknown")).strip().lower().replace(" ", "_")
    if category not in RULES:
        category = "unknown"
    if category != "unknown" or name.lower() not in ("unidentified item", "unknown"):
        for cat, pattern in KEYWORDS:
            if re.search(pattern, name.lower()):
                category = cat
                break
    bin_name, note = RULES[category]
    return {"object": name, "category": category, "bin": bin_name,
            "label": LABELS[bin_name], "note": note}


@app.get("/")
def home():
    return send_from_directory(".", "index.html")


@app.get("/health")
def health():
    return jsonify({"ok": True, "provider": "OpenRouter", "model": os.getenv("MODEL", DEFAULT_MODEL)})


@app.post("/api/classify")
def classify():
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        return jsonify({"error": "The server is missing OPENROUTER_API_KEY. Add it in Render > Environment."}), 503

    body = request.get_json(silent=True) or {}
    image = body.get("image", "")
    if not isinstance(image, str) or not re.match(r"^data:image/(jpeg|jpg|png|webp);base64,", image):
        return jsonify({"error": "A valid camera image is required."}), 400
    if len(image) > 2_000_000:
        return jsonify({"error": "Image is too large."}), 413

    ip = (request.headers.get("X-Forwarded-For", request.remote_addr or "") or "").split(",")[0].strip()
    now = time.time()
    wait = MIN_INTERVAL - (now - _last_call.get(ip, 0))
    if wait > 0:
        return jsonify({"error": "Scanning too fast. Please wait a moment.", "retry_after": int(wait) + 1, "kind": "throttle"}), 429
    _last_call[ip] = now
    if len(_last_call) > 500:
        for k in [k for k, t in _last_call.items() if now - t > 60]:
            _last_call.pop(k, None)

    model = os.getenv("MODEL", DEFAULT_MODEL)
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": PROMPT},
            {"type": "image_url", "image_url": {"url": image}},
        ]}],
        "temperature": 0,
        "max_tokens": 600,
        "reasoning": {"enabled": False},          # Nemotron "thinks" by default; we only need the label
        "response_format": {"type": "json_object"},
    }
    headers = {
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "X-Title": "Bin Buddy",
    }

    def call():
        return requests.post(API_URL, headers=headers, json=payload, timeout=45)

    def err_message(resp):
        try:
            return str(resp.json().get("error", {}).get("message", "")) or resp.text
        except Exception:
            return resp.text

    try:
        response = call()
        # If the model rejects an optional setting, drop it and retry once.
        if response.status_code in (400, 422):
            low = response.text.lower()
            dropped = False
            for opt in ("reasoning", "response_format"):
                if opt in low and opt in payload:
                    payload.pop(opt)
                    dropped = True
            if dropped:
                app.logger.warning("Retrying without unsupported option: %s", response.text[:200])
                response = call()

        if response.status_code == 429:
            detail = err_message(response)
            if re.search(r"per-day|per day|daily", detail, re.I):
                return jsonify({"error": "The free daily limit for this model has been reached. Try again tomorrow, "
                                         "or add a little credit to your OpenRouter account.",
                                "retry_after": 60, "kind": "daily"}), 429
            try:
                secs = max(10, min(180, int(float(response.headers.get("retry-after", "")))))
            except (TypeError, ValueError):
                secs = 30
            return jsonify({"error": "Rate limit reached.", "retry_after": secs, "kind": "limit"}), 429

        if response.status_code in (401, 403):
            return jsonify({"error": "OpenRouter rejected the API key. Check OPENROUTER_API_KEY in Render > Environment."}), 502
        if response.status_code == 402:
            return jsonify({"error": "OpenRouter says this account has no credit for this request."}), 502
        if response.status_code >= 400:
            return jsonify({"error": f"OpenRouter error ({response.status_code}): {err_message(response)[:200]}"}), 502

        choice = response.json()["choices"][0]
        content = choice["message"].get("content") or ""
        try:
            return jsonify({"result": apply_rules(extract_json(content)), "model": model})
        except (ValueError, TypeError):
            app.logger.warning("Unreadable AI answer. finish_reason=%s content=%r",
                               choice.get("finish_reason"), content[:300])
            if choice.get("finish_reason") == "length":
                return jsonify({"error": "The AI ran out of space before answering. Tap Scan now again."}), 502
            return jsonify({"error": "The AI returned an unreadable answer. Tap Scan now again."}), 502

    except requests.Timeout:
        return jsonify({"error": "The AI took too long to respond. Try again."}), 504
    except requests.RequestException:
        return jsonify({"error": "Could not reach OpenRouter. Try again."}), 502
    except (KeyError, ValueError, TypeError, IndexError):
        return jsonify({"error": "The AI returned an unreadable answer. Tap Scan now again."}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
