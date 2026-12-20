# SignConnect AI – ASL Alphabet Detection

A student project starter for CSC 126 Graphics and Visual Computing. It uses a YOLOv8 object-detection model for 26 ASL alphabet classes and a Flask browser application.

## Important project status

This ZIP contains the application source code and training/evaluation scripts. **It does not contain a trained `best.pt` model or a downloaded dataset.** Those must be obtained and trained by your group. The app deliberately reports that the model is missing instead of returning fake predictions.

The Roboflow dataset candidate must be checked again at the time you download it. Verify that the selected version has all 26 classes, bounding-box annotations, an allowed educational license, and the expected train/validation/test folders. Dataset class IDs and names must match `data.yaml` exactly.

## 1. Requirements

- Windows 10/11
- Python 3.10 or 3.11 recommended
- VS Code
- Google account for Colab
- Roboflow account for dataset export
- Webcam for live testing

## 2. Create a virtual environment (Windows PowerShell)

```powershell
cd SignConnect-AI
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Prepare the dataset

1. Open the selected public ASL alphabet object-detection dataset on Roboflow Universe.
2. Read its license and dataset description. Save the dataset name, source URL, license, version, and download date for documentation.
3. Inspect the selected version. Confirm that it contains bounding-box labels for A through Z, not classification-only labels or keypoints.
4. Generate/export a dataset version in **YOLOv8** format.
5. Extract it in Google Colab or your local workspace.
6. Inspect `data.yaml`, class IDs, label files, and split folders. Do not assume the sample template class order matches your export.
7. Copy `training/data.yaml.template` to `training/data.yaml` and edit the dataset path, split paths, and names to exactly match the export.

Expected common structure (your export may differ):
```text
dataset/
  train/
    images/
    labels/
  valid/
    images/
    labels/
  test/
    images/
    labels/
  data.yaml
```

A YOLO detection label row normally contains:
`class_id x_center y_center width height`
with normalized coordinates. Confirm that label files are not empty and IDs are within the class range.

## 4. Train in Google Colab

Upload or mount the exported dataset in Colab, install Ultralytics, then run:

```python
!pip install ultralytics
!python training/train.py --data /content/dataset/data.yaml --model yolov8n.pt --epochs 50 --imgsz 640 --batch 16
```

If GPU memory is insufficient, reduce batch size (for example, `--batch 8` or `--batch 4`). The rubric asks for 20–50 epochs; use 50 unless you have a documented technical reason to change it.

Training outputs are saved under:
`runs/signconnect/asl_alphabet_yolov8n/`

Download:
`runs/signconnect/asl_alphabet_yolov8n/weights/best.pt`

Also save training plots such as `results.png`, the confusion matrix, and validation metric output for your report and video.

## 5. Evaluate the model

```bash
python training/evaluate.py --weights runs/signconnect/asl_alphabet_yolov8n/weights/best.pt --data training/data.yaml
```

Record actual precision, recall, mAP50, and inference timing from the output. Include readable screenshots and labeled graphs. Do not copy example metrics from other projects.

## 6. Test on new student-captured samples

Capture new ASL sign images/videos after training. Keep them separate from the training, validation, and test sets. Record which samples were captured by your group.

```bash
python training/test_model.py --weights model/best.pt --source path/to/new_sample.jpg
python training/test_model.py --weights model/best.pt --source path/to/new_video.mp4
```

For webcam inference from the command line:
```bash
python training/test_model.py --weights model/best.pt --source 0
```

Discuss correct detections, missed detections, false detections, confidence scores, lighting/background effects, and limitations. J and Z are motion-based signs; single-frame detection cannot fully recognize their movement sequence.

## 7. Run the web application

Copy your trained `best.pt` to:
`SignConnect-AI/model/best.pt`

Then run:
```powershell
python app.py
```
Open `http://127.0.0.1:5000` in Chrome or Edge. Use localhost for webcam access. Allow camera permission.

Pages:
- `/` Home
- `/detect` Live webcam and image upload
- `/history` Detection history (stored in local SQLite database)
- `/alphabet` A–Z reference
- `/about` Project information
- `/instructions` Usage guide

## 8. Rubric-aligned submission checklist

### Dataset preparation – 20 points
- [ ] Cite dataset source, license, version, and download date.
- [ ] Explain the dataset modifications and why they were made.
- [ ] Show preprocessing/augmentation settings.
- [ ] Confirm 26 class names and annotations.

### Dataset download and structure – 20 points
- [ ] Show train/valid/test folders and image/label subfolders.
- [ ] Explain `data.yaml`, class IDs, and class names.
- [ ] Show representative images with bounding boxes.
- [ ] Explain dataset split counts.

### Model training and evaluation – 30 points
- [ ] Justify YOLOv8n selection.
- [ ] Show training command and important settings.
- [ ] Train 20–50 epochs.
- [ ] Present precision, recall, mAP50, inference speed.
- [ ] Show readable, labeled training/validation graphs.

### Testing on new data – 30 points
- [ ] Use final `best.pt`.
- [ ] Test on new student-captured images/videos separate from training data.
- [ ] Show prediction outputs and confidence scores.
- [ ] Explain correct, incorrect, and missed detections.
- [ ] Explain model limitations.

### Video
- [ ] Keep recording at or below 20 minutes.
- [ ] Upload to YouTube as Public or Unlisted.
- [ ] Submit only the YouTube link in the class Google Sheet by the deadline stated in the instructor's sheet.

## 9. Notes and limitations

- This project detects isolated visible hand-sign instances. It is not a full ASL language translator.
- J and Z require motion. This version classifies a frame and does not track the full movement path.
- Confidence is the model's confidence score, not a guarantee of correctness.
- The history database is local to the computer running Flask.
- Use only images/videos you have permission to use. Do not represent the system as a certified accessibility or communication tool.

## 10. Dataset configuration warning

`training/data.yaml.template` is a template. The actual dataset export may use different folder names or class ordering. Always use the exported `data.yaml` as the source of truth and adapt the training path accordingly.
