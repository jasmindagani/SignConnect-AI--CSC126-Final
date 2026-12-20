"""Evaluate trained weights and print the standard detection metrics."""
import argparse
from ultralytics import YOLO

p = argparse.ArgumentParser()
p.add_argument("--weights", required=True)
p.add_argument("--data", required=True)
p.add_argument("--imgsz", type=int, default=640)
args = p.parse_args()

model = YOLO(args.weights)
metrics = model.val(data=args.data, imgsz=args.imgsz, plots=True)
print(f"Precision (mean): {metrics.box.mp:.4f}")
print(f"Recall (mean):    {metrics.box.mr:.4f}")
print(f"mAP50:            {metrics.box.map50:.4f}")
print(f"mAP50-95:         {metrics.box.map:.4f}")
print("See the validation output folder for plots and confusion matrix.")
