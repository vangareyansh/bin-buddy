BIN BUDDY (OpenRouter + NVIDIA Nemotron 3.5 Super VL)

Files (all inside the bin_buddy_v8 folder on GitHub):
- index.html        the web page (camera + three bin lights)
- app.py            the server: sends one photo to the AI, then applies the sorting rules
- requirements.txt  Python packages
- render.yaml       Render Blueprint (rootDir: bin_buddy_v8)

Setup on Render
1. Get a key at openrouter.ai (Settings > Keys).
2. Render > your service > Environment:
   OPENROUTER_API_KEY = your key   (never put it on GitHub)
   MODEL = nvidia/nemotron-3.5-super-vl:free
3. Save, wait for the green tick, then hard-refresh Chrome (Ctrl+Shift+R).

How it works
AI identifies the item -> Bin Buddy's fixed rules choose the bin -> the light turns on.
Green: food scraps. Blue: dry paper, metal, glass, plastic, food wrappers, food boxes, foam.
Grey: everything else, including e-waste and batteries (separate collection).

Notes
- Only "Scan now" sends an image. Free models have small daily limits.
- The free endpoint logs requests: keep faces and personal documents out of view.
