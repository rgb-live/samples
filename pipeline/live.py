# Run it from samples/pipeline, after the deploy:  python live.py
# Run the deployed pipeline plates on a live stream and print the number plates it reads.
# Needs: python -m pip install --only-binary=:all: --find-links https://pkg.rgb.live/ "rgb-live>=0.1.8", then rgb login.
import pathlib
import time

import rgb

VIDEO = pathlib.Path(__file__).parent.parent / "videos" / "traffic-live.mp4"   # 20 s of road traffic, in this repository


def show(result):
    plates = [v["plate"] for v in result["vehicles"] if v["plate"]]
    print(f"{result['frame_ts'] / 1e6:6.1f} s  {len(result['vehicles'])} vehicles  plates: {plates}")


session = rgb.Session("samples")
try:
    # The sample video, published on a loop as a live stream called "camera"
    session.publish(rgb.File(str(VIDEO), loop=True), name="camera")

    # On every frame of the live stream, as a stream of results
    session.watch("camera", task="plates", name="readings", rate_hz=2)
    sub = session.subscribe("readings", on_message=show, on_error=lambda e: print("error:", e.code, e.message))

    time.sleep(20)                                   # watch for 20 seconds, then stop
    sub.unsubscribe()
    session.unwatch("readings")
finally:
    session.end()
