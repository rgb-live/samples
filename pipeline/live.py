# Run it from samples/pipeline, after the deploy:  python live.py
import time

import rgb

session = rgb.Session("samples")
session.publish(rgb.File("../videos/traffic-live.mp4", loop=True), name="camera")   # the sample video, on a loop

# On every frame of the live stream, as a stream of results
session.watch("camera", task="plates", rate_hz=2, name="readings")
session.subscribe("readings", on_message=print)

time.sleep(20)
session.end()
