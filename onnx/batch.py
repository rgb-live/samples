# Run it from samples/onnx, after the deploy:  python batch.py
import rgb

rgb.upload("../videos/traffic.mp4", "rgb://demo/traffic.mp4")   # a batch job reads files on the platform

# Over the stored video: one JSON line per frame
job = rgb.batch("rgb://demo/traffic.mp4", task="detect", model="room-onnx",
                params={"vocabulary": "room-onnx", "classes": ["person", "car"]},
                out="rgb://demo/room-onnx.jsonl")
print(job.wait())

rgb.download("rgb://demo/room-onnx.jsonl", "room-onnx.jsonl")
print("results are in room-onnx.jsonl")
