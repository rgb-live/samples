"""plates: follow each vehicle through a video and read its number plate."""
import rgb


def clean(text):                                  # keep letters and digits
    return "".join(c for c in text if c.isalnum()).upper()


@rgb.task(
    name="plates",
    uses=["rfdetr-seg-nano", "ppocr-v6"],         # the models it calls
    params={"type": "object",
            "properties": {"min_confidence": {"type": "number"}}},
    output={"type": "object", "required": ["vehicles", "plates"],
            "properties": {"vehicles": {"type": "array"},
                           "plates": {"type": "array"}}},
)
def plates(ctx, frame, params):
    # 1. Find the vehicles. "track" gives each an id that follows it.
    found = ctx.run("detect", {"vocabulary": "coco-80", "track": True,
                               "classes": ["car", "truck", "bus"]})
    vehicles = found["objects"]

    # 2. Read the text in each vehicle's box. With none in view, skip it.
    boxes = [v["box"] for v in vehicles]
    text = ctx.run("read", {"regions": boxes}) if boxes else {"texts": []}

    # 3. Your own logic: remember the fullest plate read for each vehicle,
    #    so it keeps its plate on frames where the plate is blurred.
    remembered = ctx.state.setdefault("plates", {})    # vehicle id -> plate
    confident = params.get("min_confidence", 0.8)
    for i, vehicle in enumerate(vehicles):
        reads = [clean(t["text"]) for t in text["texts"]
                 if t["region"] == i and t["confidence"] >= confident]
        reads = [p for p in reads if len(p) >= 5]    # not a stray letter
        plate = max(reads, key=len, default="")
        id = str(vehicle.get("track_id", ""))    # none on its first frame
        if id and len(plate) > len(remembered.get(id, "")):
            remembered[id] = plate
        vehicle["plate"] = remembered.get(id) or plate or None

    return {
        "plates": sorted(set(remembered.values())),   # every plate so far
        "vehicles": [{"id": v.get("track_id"), "label": v["label"],
                      "box": v["box"], "plate": v["plate"]}
                     for v in vehicles],
    }
