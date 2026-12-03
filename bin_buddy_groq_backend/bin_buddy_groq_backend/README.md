# Bin Buddy – Groq Vision setup

The browser sends compressed camera snapshots to this Python backend. The backend calls Groq Vision. Your API key stays on the server and is never embedded in the HTML.

## 1. Create a Groq key
Visit https://console.groq.com/keys and create a key. Do not paste it into the HTML or share it.

## 2. Deploy on Render
1. Upload the contents of this folder to a new GitHub repository.
2. In Render, choose New → Blueprint and connect the repository.
3. Render reads render.yaml and creates the web service.
4. In the Render service Environment settings, add GROQ_API_KEY with your key. Leave GROQ_MODEL as qwen/qwen3.8-27b unless selecting another vision model available in your Groq account.
5. Deploy/redeploy, open the HTTPS service URL, and allow camera access.

## Run locally (optional)
Install Python 3.10+, run `pip install -r requirements.txt`, set `GROQ_API_KEY` as an environment variable, then run `python app.py`. Open http://localhost:5000.

## Notes
- Uses Groq's OpenAI-compatible Chat Completions vision endpoint; default model is qwen/qwen3.8-27b. Confirm availability and quotas in Groq Console.
- Sends one compressed image about every 2.6 seconds while scanning. This consumes API requests/tokens; stop scanning when not needed.
- Low-confidence outputs become “unknown” rather than a forced bin recommendation. AI is not infallible; verify local municipal rules and material/cleanliness.
- Deployed camera access requires HTTPS; localhost is allowed for local testing.
