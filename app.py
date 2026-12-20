import os
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request, url_for
from werkzeug.utils import secure_filename
from ultralytics import YOLO
import cv2

# ---------------------------------------------------------
# SignConnect AI - Flask application
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "best.pt"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
OUTPUT_DIR = BASE_DIR / "static" / "results"
DATABASE_PATH = BASE_DIR / "signconnect_history.db"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024  # 12 MB

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

# Load the trained model once when the application starts.
model = None
try:
    if MODEL_PATH.is_file():
        model = YOLO(str(MODEL_PATH))
        print(f"SignConnect AI starting. Model status: READY ({MODEL_PATH})")
    else:
        print(f"WARNING: Model file not found: {MODEL_PATH}")
        print("Place your trained weights at model/best.pt.")
except Exception as exc:
    print(f"ERROR: Could not load YOLOv8 model: {exc}")


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the history table and safely upgrade an older database."""
    with get_db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL,
                detections_json TEXT NOT NULL,
                output_url TEXT NOT NULL DEFAULT ''
            )
            """
        )

        # Existing databases may have been created by an earlier app.py
        # version without the output_url column. Add it without deleting history.
        columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(detections)")
        }
        if "output_url" not in columns:
            connection.execute(
                "ALTER TABLE detections ADD COLUMN output_url TEXT NOT NULL DEFAULT ''"
            )


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def run_detection(file_storage, source, save_history=True):
    """Save an uploaded image, run YOLO, and save its annotated result."""
    if model is None:
        return None, ("The YOLOv8 model is not loaded. Check model/best.pt.", 503)

    if not file_storage or not file_storage.filename:
        return None, ("No image was provided.", 400)

    if not allowed_file(file_storage.filename):
        return None, ("Use a PNG, JPG, JPEG, or WEBP image.", 400)

    original_name = secure_filename(file_storage.filename) or "image"
    extension = Path(original_name).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{extension}"
    input_path = UPLOAD_DIR / unique_name
    output_name = f"{Path(unique_name).stem}_result.jpg"
    output_path = OUTPUT_DIR / output_name

    try:
        file_storage.save(input_path)

        results = model.predict(
            source=str(input_path),
            conf=0.25,
            verbose=False
        )

        detections = []
        total = 0

        for result in results:
            if result.boxes is not None:
                for box in result.boxes:
                    class_id = int(box.cls[0].item())
                    confidence = float(box.conf[0].item())
                    class_names = model.names
                    if isinstance(class_names, dict):
                        letter = str(class_names.get(class_id, class_id))
                    else:
                        letter = str(class_names[class_id])

                    detections.append({
                        "letter": letter,
                        "confidence": round(confidence * 100, 2)
                    })

            annotated_image = result.plot()
            if not cv2.imwrite(str(output_path), annotated_image):
                raise RuntimeError("Could not save the annotated detection image.")

        output_url = url_for(
            "static",
            filename=f"results/{output_name}"
        )

        # Save user-requested detections to local history.
        # Automatic webcam checks can opt out to avoid filling history rapidly.
        if save_history:
            with get_db_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO detections
                        (filename, source, created_at, detections_json, output_url)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        original_name,
                        source,
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        __import__("json").dumps(detections),
                        output_url
                    )
                )

        return {
            "success": True,
            "count": len(detections),
            "detections": detections,
            "annotated_url": output_url
        }, None

    except Exception as exc:
        # Remove a partial upload if processing fails.
        try:
            if input_path.exists():
                input_path.unlink()
        except OSError:
            pass
        app.logger.exception("Detection failed")
        return None, (f"Detection failed: {exc}", 500)


# ------------------------- Page routes -------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/detect")
def detection():
    return render_template("detection.html")


@app.route("/history")
def history():
    return render_template("history.html")


@app.route("/alphabet")
def alphabet():
    return render_template("alphabet.html")


@app.route("/about")
def about():
    return render_template("about.html")


# -------------------------- API routes -------------------------

@app.route("/api/status")
def api_status():
    return jsonify({
        "model_ready": model is not None,
        "application": "SignConnect AI"
    })


@app.route("/api/detect/image", methods=["POST"])
def detect_image():
    result, error = run_detection(request.files.get("image"), "Image upload")
    if error:
        message, status_code = error
        return jsonify({"error": message}), status_code
    return jsonify(result)


@app.route("/api/detect/frame", methods=["POST"])
def detect_frame():
    save_history = request.form.get("save_history", "true").lower() != "false"
    result, error = run_detection(
        request.files.get("image"),
        "Live webcam",
        save_history=save_history
    )
    if error:
        message, status_code = error
        return jsonify({"error": message}), status_code
    return jsonify(result)


@app.route("/api/history")
def api_history():
    import json

    with get_db_connection() as connection:
        rows = connection.execute(
            """
            SELECT filename, source, created_at, detections_json, output_url
            FROM detections
            ORDER BY id DESC
            LIMIT 100
            """
        ).fetchall()

    history_items = []
    for row in rows:
        history_items.append({
            "filename": row["filename"],
            "source": row["source"],
            "created_at": row["created_at"],
            "detections": json.loads(row["detections_json"]),
            "output_url": row["output_url"]
        })

    return jsonify(history_items)


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({"error": "Image is too large. Maximum file size is 12 MB."}), 413


if __name__ == "__main__":
    initialize_database()
    print("Starting SignConnect AI...")
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False,
        use_reloader=False
    )
