from flask import Flask, request, jsonify, send_from_directory
import os, re, json, requests
app = Flask(__name__, static_folder='.', static_url_path='')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
GROQ_URL = 'https://api.groq.com/openai/v1/chat/completions'
DEFAULT_MODEL = 'qwen/qwen3.8-27b'
@app.get('/')
def home(): return send_from_directory('.', 'index.html')
@app.get('/health')
def health(): return jsonify({'ok': True, 'provider': 'Groq', 'model': os.getenv('GROQ_MODEL', DEFAULT_MODEL)})
@app.post('/api/classify')
def classify():
    key = os.getenv('GROQ_API_KEY')
    if not key: return jsonify({'error': 'GROQ_API_KEY is not set on the backend. Add it in your hosting service environment variables.'}), 503
    body = request.get_json(silent=True) or {}; image = body.get('image', '')
    if not isinstance(image, str) or not re.match(r'^data:image/(jpeg|jpg|png|webp);base64,', image): return jsonify({'error': 'A valid JPEG, PNG, or WebP camera image is required.'}), 400
    if len(image) > 4_500_000: return jsonify({'error': 'Image is too large. Move closer or reduce camera resolution.'}), 413
    model = os.getenv('GROQ_MODEL', DEFAULT_MODEL)
    prompt = ('You are the visual waste-sorting assistant for Bin Buddy. Inspect the image carefully and classify the MAIN single object centered in the frame, not the background. Be conservative: do not invent material composition from appearance. Return ONLY valid JSON with exactly these keys: object (short specific common name), bin (one of green, blue, grey, unknown), confidence (integer 0-100), reason (one concise sentence). Bin rules for this app: green = food scraps and wet/organic waste; blue = clearly identifiable clean/dry recyclable paper, cardboard, metal, glass, or rigid recyclable plastic; grey = clearly non-recyclable/residual waste or items that do not fit green/blue. If the object is obscured, too small, ambiguous, a mixed-material package whose material cannot be determined, or you cannot confidently identify it, set bin to unknown and say what is unclear. Do not claim an item is recyclable merely because it looks plastic. Do not decide cleanliness unless visible. Identify wrappers/packaging specifically when possible. If confidence is below 65, use unknown.')
    try:
        resp = requests.post(GROQ_URL, headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'}, json={'model': model, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt}, {'type': 'image_url', 'image_url': {'url': image}}]}], 'temperature': 0.1, 'max_completion_tokens': 300, 'response_format': {'type': 'json_object'}}, timeout=45)
        if resp.status_code >= 400:
            try: detail = resp.json().get('error', {}).get('message', resp.text)
            except Exception: detail = resp.text
            return jsonify({'error': f'Groq API error ({resp.status_code}): {detail}'}), 502
        result = json.loads(resp.json()['choices'][0]['message']['content'])
        result['bin'] = str(result.get('bin', 'unknown')).lower()
        if result['bin'] not in ('green', 'blue', 'grey', 'unknown'): result['bin'] = 'unknown'
        result['object'] = str(result.get('object', 'Unidentified item'))[:100]
        result['reason'] = str(result.get('reason', 'Could not determine the correct bin.'))[:300]
        try: result['confidence'] = max(0, min(100, int(result.get('confidence', 0))))
        except (TypeError, ValueError): result['confidence'] = 0
        if result['confidence'] < 65: result['bin'] = 'unknown'
        return jsonify({'result': result, 'model': model})
    except requests.Timeout: return jsonify({'error': 'Groq took too long to respond. Try again in a moment.'}), 504
    except requests.RequestException as e: return jsonify({'error': f'Could not reach Groq: {e}'}), 502
    except (KeyError, ValueError, TypeError, IndexError): return jsonify({'error': 'Groq returned an unreadable result. Try scanning again.'}), 502
if __name__ == '__main__': app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5000')))
