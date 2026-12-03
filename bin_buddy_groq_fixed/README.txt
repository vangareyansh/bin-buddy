# Bin Buddy – updated Groq version

## What changed
- Removed the dashed camera target box; the live video remains unobstructed.
- Slowed automatic AI checks to about once every 35 seconds and added a manual **Scan now** button.
- Reduced uploaded camera snapshots to a maximum 640px edge and JPEG quality 62 to reduce token usage.
- Added friendly handling for Groq HTTP 429 rate limits and automatic cooldown.
- Improved sorting instructions: foam/thermocol packaging maps to Blue in this app; phones and batteries map to Grey with explicit separate-collection guidance.
- Kept the camera running while classification is processed.

## Files
- `app.py`
- `index.html`
- `requirements.txt`
- `render.yaml`

## GitHub folder layout
These files belong in:
`bin_buddy_groq_backend/bin_buddy_groq_backend/`

The root `render.yaml` path should remain the Blueprint file path you already selected. The `rootDir` in this file points the service at the nested application folder.

## Deploy
1. In GitHub, open `bin_buddy_groq_backend/bin_buddy_groq_backend/`.
2. Replace `app.py`, `index.html`, `requirements.txt` with the matching files from this package.
3. Keep your existing `render.yaml` Blueprint in the same path, or use the included updated `render.yaml` if it is the Blueprint file Render reads.
4. Commit the changes.
5. In Render, use Manual sync on the Blueprint, then deploy the latest commit.
6. Keep `GROQ_API_KEY` in Render Environment only. Never commit the key to GitHub.

## Notes
The free Groq tier has changing model and token limits. The slower scan interval reduces requests but cannot guarantee no rate limits. Foam acceptance and e-waste collection rules vary by municipality; confirm local rules. The app's Grey result for phones/batteries means separate collection, not disposal in ordinary mixed household trash.
