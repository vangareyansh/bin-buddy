BIN BUDDY V7 — OVERLAY FIX + FOOD PACKAGING BLUE + MANUAL SCANS

Replace BOTH files in:
bin_buddy_groq_backend/bin_buddy_groq_backend/

1. index.html
2. app.py

Commit changes and deploy latest commit on Render.

V7:
- Once live video is ready, JavaScript sets hidden=true and display:none on BOTH the
  dotted guide and startup text. They cannot remain over the live video.
- On Stop scan, the startup guide and text return.
- Food wrappers and food packaging boxes are forced to BLUE when identified,
  even if Groq's explanation says it cannot determine exact material.
- This rule is applied in both the browser and backend.
- Automatic/timed AI scans are removed. Camera start makes ZERO Groq requests.
  Only pressing Scan now sends one image. This prevents repeated background
  token usage and gives the user control over Groq calls.

Keep GROQ_API_KEY in Render Environment Variables. Do not commit it to GitHub.
After deployment, hard-refresh with Ctrl+Shift+R.
