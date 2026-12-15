# Run it from samples/pipeline, after the deploy:  python batch.py
import rgb

rgb.upload("../videos/traffic.mp4", "rgb://demo/traffic.mp4")   # a batch job reads files on the platform

# Over the stored video: one JSON line per frame
job = rgb.batch("rgb://demo/traffic.mp4", task="plates", rate_hz=5,
                out="rgb://demo/plates.jsonl")
print(job.wait())

rgb.download("rgb://demo/plates.jsonl", "plates.jsonl")
print("results are in plates.jsonl")
