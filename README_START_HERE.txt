SIGNCONNECT AI - UPDATED PROJECT
================================

IMPORTANT:
1. This ZIP does NOT contain your trained model weights (best.pt).
2. Put your existing trained file at: model/best.pt
3. This update improves the interface and adds optional automatic webcam checks.
4. It does NOT retrain or magically improve the model's actual accuracy. Model accuracy
   depends on the training data, class mapping, and evaluation results.

PROJECT SETUP (Windows / VS Code)
---------------------------------
1. Extract this ZIP.
2. Open the extracted SignConnect_AI_Updated folder in VS Code.
3. Copy your trained best.pt into the model folder:
      model/best.pt
4. Open a terminal in this folder.
5. Create and activate a virtual environment if needed:
      py -m venv .venv
      .venv\Scripts\activate
6. Install requirements:
      python -m pip install -r requirements.txt
7. Start the app:
      python app.py
8. Open:
      http://127.0.0.1:5001

FEATURES
--------
- Home, Detection, History, ASL Alphabet, and About pages
- Image upload detection
- Manual webcam frame detection (saves to history)
- Optional automatic webcam checks (does not save every frame to history)
- SQLite history with safe output_url column migration
- Responsive violet/lavender UI

MODEL ACCURACY NOTES
--------------------
The confidence score is not the same as model accuracy. To improve actual accuracy,
we must inspect the training dataset, class order, validation metrics, and test images.
Do not change the class order in data.yaml unless it exactly matches the dataset labels.
ASL J and Z require motion-aware recognition; a single still image cannot capture
their complete movement.

If the model is missing, the website can open but detection will return a model-not-loaded
message until model/best.pt is added.


DESIGN UPDATE (20 DEC 2026)
- Updated the interface to a minimal dark charcoal and warm-gold visual style inspired by the supplied reference.
- Simplified the homepage and detection workspace.
- Added clear hover states, responsive layouts, and stronger result-letter emphasis.
- Existing Flask routes, YOLO inference logic, webcam/upload JavaScript, and history behavior were preserved.
- Keep your trained model at model/best.pt. It is not included in this ZIP.


ASL ALPHABET PAGE UPDATE
------------------------
- Replaced the plain A-Z letter tiles with an illustrated ASL fingerspelling alphabet chart.
- Added a responsive chart frame, hover styling, a learning note for moving letters J and Z,
  and a source/license credit.
- The chart image is loaded from Wikimedia Commons, so an internet connection is required
  for the hand illustrations to appear. The rest of the local application works as before.
- Chart source: https://commons.wikimedia.org/wiki/File:Asl_alphabet_gallaudet_ann.svg
  The file is marked public domain on Wikimedia Commons.
