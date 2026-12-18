import json
import rgb

VIDEO = "https://raw.githubusercontent.com/rgb-live/samples/main/videos/traffic-live.mp4"   # any MP4 at an https address

job = rgb.batch(VIDEO, "detect", {"classes": ["car"], "track": True}, out="rgb://demo/cars.jsonl")
print(job.wait(), job["frames_done"], "frames")

rgb.download("rgb://demo/cars.jsonl", "cars.jsonl")     # one JSON line per frame
cars = set()
for line in open("cars.jsonl"):
    for car in json.loads(line)["objects"]:
        cars.add(car.get("track_id"))
print(len(cars - {None}), "cars tracked; boxes saved in cars.jsonl")
