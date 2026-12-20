"""Train a YOLOv8 object detector for ASL alphabet letters.
Run in Colab or a Python environment with Ultralytics installed.
"""
import argparse
from ultralytics import YOLO

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, help="Path to exported YOLOv8 data.yaml")
    parser.add_argument("--model", default="yolov8n.pt", help="YOLOv8 variant checkpoint")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--project", default="runs/signconnect")
    parser.add_argument("--name", default="asl_alphabet_yolov8n")
    args = parser.parse_args()

    detector = YOLO(args.model)
    detector.train(
        data=args.data, epochs=args.epochs, imgsz=args.imgsz,
        batch=args.batch, project=args.project, name=args.name,
        patience=15, plots=True, degrees=8, translate=0.08,
        scale=0.15, fliplr=0.0, flipud=0.0
    )
    print("Training finished. Best weights are normally saved under:")
    print(f"{args.project}/{args.name}/weights/best.pt")

if __name__ == "__main__":
    main()
