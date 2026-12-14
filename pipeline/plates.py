"""plates: a custom task that finds vehicles and reads their number plates.

Two steps on each frame: detect cars, trucks and buses with the platform's default model, then read the text
inside each vehicle's box. A plate is the longest text read in the box at or above `min_confidence`, with spaces
removed.
"""
import rgb

VEHICLES = ["car", "truck", "bus"]
BOX = {"type": "array", "items": {"type": "number", "minimum": 0, "maximum": 1}, "minItems": 4, "maxItems": 4}


@rgb.task(
    name="plates",
    params={"type": "object", "additionalProperties": False, "properties": {
        "min_confidence": {"type": "number", "minimum": 0, "maximum": 1, "default": 0.8}}},
    output={"type": "object", "additionalProperties": False, "required": ["vehicles"], "properties": {
        "vehicles": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["label", "box", "plate"], "properties": {
            "label": {"type": "string"}, "box": BOX, "plate": {"type": ["string", "null"]}, "confidence": {"type": "number"}}}}}},
)
def plates(ctx, frame, params):
    found = ctx.run("detect", {"vocabulary": "coco-80", "classes": VEHICLES})
    vehicles = found["objects"]
    if not vehicles:
        return {"vehicles": []}                          # nothing to read: one task run, not two
    text = ctx.run("read", {"regions": [v["box"] for v in vehicles]})
    out = []
    for i, vehicle in enumerate(vehicles):
        lines = [t for t in text["texts"] if t["region"] == i and t["confidence"] >= params.get("min_confidence", 0.8)]
        best = max(lines, key=lambda t: len(t["text"]), default=None)
        entry = {"label": vehicle["label"], "box": vehicle["box"], "plate": best["text"].replace(" ", "") if best else None}
        if best:
            entry["confidence"] = best["confidence"]
        out.append(entry)
    return {"vehicles": out}
