BIN BUDDY V4 — WRAPPER RULE + DOTTED CAMERA GUIDE

Replace these two files in your GitHub repository folder:
bin_buddy_groq_backend/bin_buddy_groq_backend/

1. app.py
2. index.html

Then commit the changes and deploy the latest commit on Render.

Changes:
- Recognized KitKat/Kit Kat wrappers, snack wrappers, chocolate packets/wrappers,
  chips packets, and food sachets are automatically assigned to BLUE.
- The AI no longer needs to decide whether the wrapper's layers are plastic,
  foil-laminated plastic, or paper before choosing the bin.
- The camera aiming guide is restored as a dotted outline, not a solid line.
- The dotted guide is only a visual aiming guide; it does not detect or crop objects.

Keep GROQ_API_KEY in Render Environment Variables only. Never upload the key to GitHub.
