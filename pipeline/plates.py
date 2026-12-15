"""plates: follow each vehicle through a video and read its number plate."""
import rgb


@rgb.task(
    name="plates",
    params={"type": "object", "properties": {"min_confidence": {"type": "number"}}},
    output={"type": "object", "required": ["vehicles", "plates"],
            "properties": {"vehicles": {"type": "array"}, "plates": {"type": "array"}}},
)
def plates(ctx, frame, params):
    # 1. Find the vehicles. "track" gives each one an id that follows it from frame to frame.
    found = ctx.run("detect", {"vocabulary": "coco-80", "classes": ["car", "truck", "bus"], "track": True})
    vehicles = found["objects"]

    # 2. Read the text inside each vehicle's box. With no vehicle in view, read is not run at all.
    text = ctx.run("read", {"regions": [v["box"] for v in vehicles]}) if vehicles else {"texts": []}

    # 3. Your own logic: remember the fullest plate read for each vehicle, so it keeps its plate
    #    on frames where the plate is blurred or hidden.
    remembered = ctx.state.setdefault("plates", {})        # vehicle id -> plate
    for i, vehicle in enumerate(vehicles):
        reads = ["".join(c for c in t["text"] if c.isalnum()).upper() for t in text["texts"]
                 if t["region"] == i and t["confidence"] >= params.get("min_confidence", 0.8)]
        plate = max((p for p in reads if len(p) >= 5), key=len, default="")   # letters and digits, five or more
        id = str(vehicle.get("track_id", ""))              # a vehicle has no id on the first frame it appears
        if id and len(plate) > len(remembered.get(id, "")):
            remembered[id] = plate
        vehicle["plate"] = remembered.get(id) or plate or None

    return {"vehicles": [{"id": v.get("track_id"), "label": v["label"], "box": v["box"], "plate": v["plate"]} for v in vehicles],
            "plates": sorted(set(remembered.values()))}    # every plate read so far
