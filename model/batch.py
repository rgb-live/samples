# Run it from samples/model, after the deploy:  python batch.py
import rgb

rgb.upload("../videos/traffic.mp4", "rgb://demo/traffic.mp4")   # a batch job reads files on the platform

# Over the stored video: one JSON line per frame
job = rgb.batch("rgb://demo/traffic.mp4", task="detect", model="room-dfine",
                params={"vocabulary": "room-dfine", "classes": ["person", "car"]},
                out="rgb://demo/room-dfine.jsonl")
print(job.wait())

rgb.download("rgb://demo/room-dfine.jsonl", "room-dfine.jsonl")
print("results are in room-dfine.jsonl")
