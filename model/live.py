# Run it from samples/model, after the deploy:  python live.py
import time
import rgb

session = rgb.Session("samples")
session.publish(rgb.File("../videos/traffic-live.mp4", loop=True), name="camera")   # the sample video, on a loop

# On every frame of the live stream, as a stream of results
session.attach("camera", task="detect", model="room-dfine", name="detections",
               params={"vocabulary": "room-dfine", "classes": ["person", "car"]})
session.subscribe("detections", on_message=print)

time.sleep(20)
session.end()
