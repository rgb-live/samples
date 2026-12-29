# watch.py: get told when something happens on a live stream: one rule, checked twice a second.
# Needs: pip install --find-links https://pkg.rgb.live/ "rgb-live>=0.2.13", then rgb login (or RGB_API_KEY set).
import pathlib
import time
import urllib.request

import rgb

SAMPLE = "person_enters_raises_hands_67s.mp4"     # 67.2 s; both hands raised 17.75-21.0 s and 34.75-39.0 s
CLIP_S = 67.2
RULE = "a person has both hands raised above their head"   # word it positively: say what is there

if not pathlib.Path(SAMPLE).exists():
    urllib.request.urlretrieve("https://pkg.rgb.live/samples/" + SAMPLE, SAMPLE)

holding = False                                     # the platform reports every check; changes are ours to find


def show(result):
    global holding
    event = result["events"][0]                         # one rule, so one entry
    if event["fired"] != holding:
        holding = event["fired"]
        at = (result["frame_ts"] / 1e6) % CLIP_S
        print(f"{at:5.1f} s  {'fired' if holding else 'cleared'}  score {event['score']:.2f}")


session = rgb.Session("watch-demo")
try:
    session.publish(rgb.File(SAMPLE, loop=True), name="cam")
    # A watch keeps running on the platform; its results are a stream of their own, here "alerts".
    session.attach("cam", task="events", name="alerts", rate_hz=2, params={"rules": [RULE]})
    sub = session.subscribe("alerts", on_message=show,
                            on_error=lambda e: print("error:", e.code, e.message))
    time.sleep(CLIP_S + 5)                              # one loop of the clip
    sub.unsubscribe()
    session.detach("alerts")                            # a watch runs, and is charged, until it is removed
finally:
    session.end()
