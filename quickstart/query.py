import rgb

with open("frame.jpg", "rb") as frame:
    reply = rgb.run(frame, "query", {"prompt": "Is there a red car in this picture?", "answer": "boolean"}, model="qwen3.5-4b")
print(reply.result)
