# Run it from samples/pipeline, after the deploy:  python batch.py
# Run the deployed pipeline plates over a stored video and list each number plate once.
# Needs: python -m pip install --only-binary=:all: --find-links https://pkg.rgb.live/ "rgb-live>=0.1.8", then rgb login.
import json
import pathlib

import rgb

VIDEO = pathlib.Path(__file__).parent.parent / "videos" / "traffic.mp4"   # 20 s of road traffic, in this repository

# A batch job reads files on the platform, so upload the video first
rgb.upload(str(VIDEO), "rgb://demo/traffic.mp4")

# Over the stored video: one JSON line per frame processed
job = rgb.batch("rgb://demo/traffic.mp4", task="plates", rate_hz=5,
                out="rgb://demo/plates.jsonl", on_error=lambda e: print("error:", e.code, e.message))
state = job.wait()                                   # completed, failed or cancelled
print("job", job["id"], state, job["frames_done"], "frames")

if state == "completed":
    rgb.download("rgb://demo/plates.jsonl", "plates.jsonl")
    with open("plates.jsonl") as results:
        first_seen = {}
        for line in results:
            result = json.loads(line)
            for vehicle in result["vehicles"]:
                if vehicle["plate"] and vehicle["plate"] not in first_seen:
                    first_seen[vehicle["plate"]] = result["frame_ts"] / 1e6
    for plate, seconds in first_seen.items():
        print(f"{plate}  first read at {seconds:.1f} s")
    rgb.rm("rgb://demo/plates.jsonl")
rgb.rm("rgb://demo/traffic.mp4")
