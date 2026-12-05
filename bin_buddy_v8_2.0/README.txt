BIN BUDDY V8

Replace index.html and app.py in bin_buddy_groq_backend/bin_buddy_groq_backend/
(render.yaml and requirements.txt are unchanged). Commit, then deploy on Render.
Keep GROQ_API_KEY in Render Environment Variables. Hard-refresh Chrome: Ctrl+Shift+R.

What changed
- Rule: AI identifies the object -> app.py applies fixed rules -> the bin is shown.
  The AI only returns {object, category}. It never chooses the bin or discusses materials.
- Food wrappers, food boxes and foam -> Blue. Food scraps -> Green.
  E-waste, batteries and everything else -> Grey (with separate-collection note).
- Camera overlay: the dotted guide and start text are hidden by one CSS class
  (.live) the moment video plays, and return only when stopped.
- Fixed crash: the old stop() referenced an undefined variable (runId), so Stop
  scan failed partway. Removed.
- Fixed: the <video> element had no sizing CSS.
- Requests: camera start sends nothing. Only "Scan now" sends ONE image
  (max 640 px, JPEG 0.7) with a much shorter prompt and max 200 output tokens.
- 429 handling: shows the wait time, disables Scan now with a countdown, camera
  stays on, then re-enables. Server also blocks scans closer than 2 seconds apart.
- Consistency: temperature 0, centre crop, and name-based keyword rules that
  correct wrong categories (e.g. "KitKat wrapper" is always Blue).
- Status line shows exactly one of: camera off / waiting for permission /
  camera live / sending image / complete / rate limited (with seconds).
- Chrome: https check, clear messages for blocked / busy / missing camera,
  8s no-frame timeout, camera picker populated after permission, webcam preview
  mirrored (the captured image is not mirrored).
