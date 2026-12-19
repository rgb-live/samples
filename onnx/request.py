# Run it from samples/onnx, after the deploy:  python request.py
import rgb

# On one picture, as a single HTTP request: no session and no video
with open("tests/traffic-10s.jpg", "rb") as picture:
    reply = rgb.infer(picture, "detect", {"vocabulary": "room-onnx", "classes": ["person", "car"]}, model="room-onnx")
print(reply.result)
