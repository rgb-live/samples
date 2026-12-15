# Run it from samples/model, after the deploy:  python batch.py
# Run the deployed model room-dfine over a stored video and print what it finds in each frame.
# Needs: python -m pip install --only-binary=:all: --find-links https://pkg.rgb.live/ "rgb-live>=0.1.8", then rgb login.
import collections
import json
import pathlib

import rgb

VIDEO = pathlib.Path(__file__).parent.parent / "videos" / "traffic.mp4"   # 20 s of road traffic, in this repository

# A batch job reads files on the platform, so upload the video first
rgb.upload(str(VIDEO), "rgb://demo/traffic.mp4")

# Over the stored video: one JSON line per frame processed
job = rgb.batch("rgb://demo/traffic.mp4", task="detect", model="room-dfine", rate_hz=2,
                params={"vocabulary": "room-dfine", "classes": ["person", "car"]},
                out="rgb://demo/room-dfine.jsonl", on_error=lambda e: print("error:", e.code, e.message))
state = job.wait()                                   # completed, failed or cancelled
print("job", job["id"], state, job["frames_done"], "frames")

if state == "completed":
    rgb.download("rgb://demo/room-dfine.jsonl", "room-dfine.jsonl")
    with open("room-dfine.jsonl") as results:
        for line in results:
            result = json.loads(line)
            labels = collections.Counter(o["label"] for o in result["objects"])
            print(f"{result['frame_ts'] / 1e6:6.1f} s  {dict(labels)}")
    rgb.rm("rgb://demo/room-dfine.jsonl")
rgb.rm("rgb://demo/traffic.mp4")
