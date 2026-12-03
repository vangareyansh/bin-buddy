BIN BUDDY V6 — CAMERA OVERLAY + WRAPPER RECOGNITION FIX

Replace BOTH files in:
bin_buddy_groq_backend/bin_buddy_groq_backend/

1. index.html
2. app.py

Then commit the changes and deploy the latest commit on Render.

V6 fixes:
- Corrected malformed CSS that prevented the dotted guide and "Camera off" message
  from disappearing after the live camera feed starts.
- The overlay now hides as soon as a live video frame is confirmed.
- Camera snapshots now use a larger 768px maximum dimension and a generous
  centre crop to make a centred item easier for the vision model to inspect.
- Stronger vision instructions identify visible flexible snack/chocolate packets
  as snack wrappers and assign BLUE under Bin Buddy's rules.
- Deterministic backend override still assigns BLUE when the returned object
  description identifies a wrapper, KitKat, chocolate packet, or snack packet.

Keep GROQ_API_KEY in Render Environment Variables. Do not put it in GitHub.
Note: vision models can still miss an item if it is too far away, blurred, hidden,
or outside the centre crop. Hold one item close and centred for best results.
