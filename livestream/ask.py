import rgb

session = rgb.Session("livestream")     # the session your webcam is published into
answer = session.ask("cam", "query", {"prompt": "In one sentence, what do you see?"})
print(answer["text"])
