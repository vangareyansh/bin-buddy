from flask import Flask, request, jsonify, send_from_directory
import os
import re
import json
import requests

app = Flask(__name__, static_folder=".", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "qwen/qwen3.8-27b"


@app.get("/")
def home():
    return send_from_directory(".", "index.html")


@app.get("/health")
def health():
    return jsonify({
        "ok": True,
        "provider": "Groq",
        "model": os.getenv("GROQ_MODEL", DEFAULT_MODEL)
    })


@app.post("/api/classify")
def classify():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return jsonify({"error": "The server is missing GROQ_API_KEY. Add it in Render → Environment."}), 503

    body = request.get_json(silent=True) or {}
    image = body.get("image", "")
    if not isinstance(image, str) or not re.match(r"^data:image/(jpeg|jpg|png|webp);base64,", image):
        return jsonify({"error": "A valid camera image is required."}), 400
    if len(image) > 2_000_000:
        return jsonify({"error": "Image is too large. Move closer or reduce camera resolution."}), 413

    model = os.getenv("GROQ_MODEL", DEFAULT_MODEL)
    prompt = """
You are Bin Buddy, a practical waste-sorting assistant. Identify the main visible item and ALWAYS give the best matching bin when the item can reasonably be identified. Do not reject an item just because it is old, unusual, electronic, or not a common household object. Do not say an item is "not classical trash".

Return ONLY valid JSON with exactly these keys:
object: short specific name of the visible item
bin: exactly one of green, blue, grey, unknown
confidence: integer 0-100
reason: one short, useful sentence explaining where it goes

Bin Buddy's sorting rules:
- GREEN: food scraps, leftovers, fruit/vegetable peels, garden/organic wet waste.
- BLUE: dry recyclable paper, cardboard, metal, glass, rigid plastic, plastic bottles, plastic packaging, and ALL food wrappers and food packaging boxes (including chocolate, KitKat, candy, chips, biscuit and snack wrappers, pizza/cereal/takeaway food boxes). For this app, ALL identifiable food wrappers and food boxes MUST be BLUE, even if exact material layers cannot be determined. Clean foam/thermocol/styrofoam packaging is also BLUE in this app. Mention that local collection rules can vary.
- GREY: residual/non-recyclable waste and items requiring a special collection route, such as old mobile phones, chargers, cables, batteries, bulbs, and electronic devices. Do NOT classify snack wrappers as GREY. For e-waste or batteries, explicitly say "Grey / separate e-waste or hazardous-waste collection — do not put in ordinary household trash." Grey means keep it out of regular recycling; it does NOT mean throw electronics loose into a normal bin.
- If a recognizable item is dirty or contaminated, choose the best practical bin and explain the contamination. Do not invent material composition.
- If multiple items are visible, identify the most prominent item.
- Use UNKNOWN only if the item genuinely cannot be identified from the image, is mostly hidden, or there is no clear item. Do not use unknown merely because it is uncommon.
- Keep the reason concise and actionable.
"""
    try:
        response = requests.post(
            GROQ_URL,
            headers={
                "Authorization": "Bearer " + key,
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": [{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image}}
                    ]
                }],
                "temperature": 0.1,
                "max_completion_tokens": 220,
                "response_format": {"type": "json_object"}
            },
            timeout=45
        )

        if response.status_code == 429:
            detail = "Groq is temporarily rate-limiting requests. Wait a little and try again."
            try:
                detail = response.json().get("error", {}).get("message", detail)
            except Exception:
                pass
            retry_after = response.headers.get("retry-after", "")
            match = re.search(r"try again in\s+([\d.]+)\s*s", detail, re.I)
            if match:
                retry_after = match.group(1)
            try:
                retry_seconds = max(30, min(180, int(float(retry_after))))
            except (TypeError, ValueError):
                retry_seconds = 60
            return jsonify({
                "error": "Groq is busy or the free-tier token limit was reached. Please wait before scanning again.",
                "retry_after": retry_seconds
            }), 429

        if response.status_code >= 400:
            try:
                detail = response.json().get("error", {}).get("message", response.text)
            except Exception:
                detail = response.text
            return jsonify({"error": f"Groq API error ({response.status_code}): {detail}"}), 502

        result = json.loads(response.json()["choices"][0]["message"]["content"])
        result["bin"] = str(result.get("bin", "unknown")).lower()
        if result["bin"] not in ("green", "blue", "grey", "unknown"):
            result["bin"] = "unknown"
        result["object"] = str(result.get("object", "Unidentified item"))[:100]
        result["reason"] = str(result.get("reason", "Could not determine the correct bin."))[:300]
        try:
            result["confidence"] = max(0, min(100, int(result.get("confidence", 0))))
        except (TypeError, ValueError):
            result["confidence"] = 0

        # Bin Buddy's agreed rule: recognizable snack wrappers go to BLUE.
        # The model need not identify the exact plastic/foil/paper layers first.
        item_name = (result["object"] + " " + result["reason"]).lower()
        snack_wrapper_terms = (
            "wrapper", "kitkat", "kit kat", "chocolate", "candy", "sweet packet",
            "snack packet", "chips packet", "crisp packet", "biscuit packet",
            "food packet", "food sachet", "snack sachet", "confectionery packet",
            "food box", "pizza box", "cereal box", "takeaway box"
        )
        if any(term in item_name for term in snack_wrapper_terms):
            result["bin"] = "blue"
            result["confidence"] = max(result["confidence"], 85)
            result["reason"] = (
                "Snack wrapper identified. Put it in the Blue bin under Bin Buddy's "
                "sorting rules; local recycling facilities may vary."
            )

        # Only use UNKNOWN when the item itself cannot be identified.
        if result["confidence"] < 35:
            result["bin"] = "unknown"

        return jsonify({"result": result, "model": model})

    except requests.Timeout:
        return jsonify({"error": "Groq took too long to respond. The camera is still running; try again shortly."}), 504
    except requests.RequestException:
        return jsonify({"error": "Could not reach Groq. Check the server connection and try again."}), 502
    except (KeyError, ValueError, TypeError, IndexError):
        return jsonify({"error": "Groq returned an unreadable result. Try scanning again."}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
