"""Run inference on NEW student-captured images or videos, not training samples."""
import argparse
from ultralytics import YOLO

p = argparse.ArgumentParser()
p.add_argument("--weights", required=True)
p.add_argument("--source", required=True, help="Path to new image, video, or webcam index 0")
p.add_argument("--conf", type=float, default=0.25)
p.add_argument("--imgsz", type=int, default=640)
args = p.parse_args()

model = YOLO(args.weights)
model.predict(source=args.source, conf=args.conf, imgsz=args.imgsz,
              save=True, show=False, project="runs/student_tests",
              name="unseen_samples")
print("Predictions saved under runs/student_tests/unseen_samples.")
