# Run it from samples/pipeline, after the deploy:  python batch.py
import json
import rgb

# Over a stored video, here one at a web address: one JSON line per frame
job = rgb.batch("https://pkg.rgb.live/samples/rush_hour_1080p25_20s.mp4", task="plates", rate_hz=5,
                out="rgb://demo/plates.jsonl",
                on_progress=lambda job: print(job["state"], job["frames_done"], "frames"))
print(job.wait())

rgb.download("rgb://demo/plates.jsonl", "plates.jsonl")
*_, last = open("plates.jsonl")
print("plates read:", json.loads(last)["plates"])
