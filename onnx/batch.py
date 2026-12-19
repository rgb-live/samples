# Run it from samples/onnx, after the deploy:  python batch.py
import rgb

# Over a stored video, here one at a web address: one JSON line per frame
job = rgb.batch("https://pkg.rgb.live/samples/rush_hour_1080p25_20s.mp4", task="detect", model="room-onnx",
                params={"vocabulary": "room-onnx", "classes": ["person", "car"]},
                out="rgb://demo/room-onnx.jsonl",
                on_progress=lambda job: print(job["state"], job["frames_done"], "frames"))
print(job.wait())

rgb.download("rgb://demo/room-onnx.jsonl", "room-onnx.jsonl")
print("results are in room-onnx.jsonl")
