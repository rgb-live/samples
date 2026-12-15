# Run it from samples/model, after the deploy:  python live.py
# Run the deployed model room-dfine on a live stream and print what it finds.
# Needs: python -m pip install --only-binary=:all: --find-links https://pkg.rgb.live/ "rgb-live>=0.1.8", then rgb login.
import collections
import pathlib
import time

import rgb

VIDEO = pathlib.Path(__file__).parent.parent / "videos" / "traffic-live.mp4"   # 20 s of road traffic, in this repository


def show(result):
    labels = collections.Counter(o["label"] for o in result["objects"])
    print(f"{result['frame_ts'] / 1e6:6.1f} s  {dict(labels)}")


session = rgb.Session("samples")
try:
    # The sample video, published on a loop as a live stream called "camera"
    session.publish(rgb.File(str(VIDEO), loop=True), name="camera")

    # On every frame of the live stream, as a stream of results
    session.watch("camera", task="detect", model="room-dfine", name="detections", rate_hz=5,
              params={"vocabulary": "room-dfine", "classes": ["person", "car"]})
    sub = session.subscribe("detections", on_message=show, on_error=lambda e: print("error:", e.code, e.message))

    time.sleep(20)                                   # watch for 20 seconds, then stop
    sub.unsubscribe()
    session.unwatch("detections")
finally:
    session.end()
