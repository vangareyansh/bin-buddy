BIN BUDDY – GROQ UPDATE (V2)

Replace the existing files in:
bin_buddy_groq_backend/bin_buddy_groq_backend/

Replace app.py, index.html, requirements.txt, and render.yaml.
Commit the changes to GitHub, then deploy the latest commit in Render.

Keep GROQ_API_KEY only in Render Environment Variables. Never put the key in GitHub.

Changes:
- Removed the camera overlay/message that covered the video.
- Camera-ended event updates the app status instead of leaving a misleading Stop scan state.
- Reduced camera snapshot size and JPEG quality to lower image-token use.
- Slowed automatic scans to once per minute.
- A Groq 429 rate-limit response now gives a short explanation and leaves the camera running.
- Snack wrappers and clean foam packaging are mapped to Blue in this app, following your requested sorting rule.

Important:
A Groq 429 rate-limit is imposed by Groq's account/model limits. Smaller images and slower scans can reduce usage, but cannot remove the limit. Wait for the retry period or check Groq usage/limits if it continues.
Follow local municipal waste-collection rules.
